import base64
import json
import threading

import rclpy
import websocket

from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
from vision_msgs.msg import (
    Detection2D,
    Detection2DArray,
    ObjectHypothesisWithPose,
)


class ReCameraVisionNode(Node):

    def __init__(self):
        super().__init__("recamera_vision_node")
        self.is_configured = False

        # -------------------------------------------------
        # 1. ROS2 参数
        # -------------------------------------------------

        # 声明 reCamera IP 参数，启动时必须显式传入。
        self.declare_parameter(
            "recamera_ip",
            "",
        )

        # 从 ROS2 参数中读取 reCamera IP
        recamera_ip = (
            self.get_parameter("recamera_ip")
            .get_parameter_value()
            .string_value
        )

        if not recamera_ip:
            self.get_logger().error(
                "Parameter 'recamera_ip' is required. "
                "Set it with recamera_ip:=<IP>."
            )
            return

        # 根据 IP 拼接 WebSocket 地址
        self.ws_url = f"ws://{recamera_ip}:8090"
        self.is_configured = True

        # -------------------------------------------------
        # 2. ROS2 Publisher
        # -------------------------------------------------

        # 发布标准 ROS2 目标检测结果
        self.detection_publisher = self.create_publisher(
            Detection2DArray,
            "/recamera/detections",
            10,
        )

        # 直接发布 reCamera 已编码的 JPEG，不在核心节点中解码图像。
        self.image_publisher = self.create_publisher(
            CompressedImage,
            "/recamera/image/compressed",
            10,
        )

        self.get_logger().info(
            "reCamera Vision Node started"
        )

        self.get_logger().info(
            f"reCamera WebSocket URL: {self.ws_url}"
        )

        # -------------------------------------------------
        # 3. 启动 WebSocket 线程
        # -------------------------------------------------

        # WebSocket 会持续等待数据，
        # 所以放在独立线程中，避免阻塞 ROS2 主线程。
        self.ws_thread = threading.Thread(
            target=self.run_websocket,
            daemon=True,
        )

        self.ws_thread.start()

    def run_websocket(self):
        """连接 reCamera WebSocket。"""

        ws = websocket.WebSocketApp(
            self.ws_url,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close,
        )

        ws.run_forever()

    def on_open(self, ws):
        """WebSocket 成功连接时调用。"""

        self.get_logger().info(
            f"Connected to reCamera WebSocket: {self.ws_url}"
        )

    def on_message(self, ws, message):
        """处理 reCamera 实时推理数据。"""

        try:
            # reCamera 发送的数据可能是 bytes，也可能是字符串
            if isinstance(message, bytes):
                message = message.decode("utf-8")

            obj = json.loads(message)

            # 只处理模型实时推理结果
            if obj.get("name") != "invoke":
                return

            data = obj.get("data", {})

            boxes = data.get("boxes", [])
            labels = data.get("labels", [])
            image_base64 = data.get("image")

            # -------------------------------------------------
            # 4. 发布 Detection2DArray
            # -------------------------------------------------

            detection_array = Detection2DArray()

            # 当前 ROS2 时间
            detection_array.header.stamp = (
                self.get_clock().now().to_msg()
            )

            # 表示这份数据来自 reCamera
            detection_array.header.frame_id = "recamera"

            for i, box in enumerate(boxes):

                # reCamera bbox 格式：
                # [center_x, center_y, width, height, score, class_id]
                if len(box) != 6:
                    continue

                x, y, width, height, score, class_id = box

                # 获取类别名称
                if i < len(labels):
                    label = labels[i]
                else:
                    label = str(class_id)

                detection = Detection2D()
                detection.header = detection_array.header

                # bbox 中心坐标
                detection.bbox.center.position.x = float(x)
                detection.bbox.center.position.y = float(y)
                detection.bbox.center.theta = 0.0

                # bbox 宽、高
                detection.bbox.size_x = float(width)
                detection.bbox.size_y = float(height)

                # 类别和置信度
                hypothesis = ObjectHypothesisWithPose()

                hypothesis.hypothesis.class_id = label

                # reCamera 返回 0~100
                # vision_msgs 通常使用 0.0~1.0
                hypothesis.hypothesis.score = (
                    float(score) / 100.0
                )

                detection.results.append(hypothesis)

                detection_array.detections.append(detection)

            # 发布结构化目标检测结果
            self.detection_publisher.publish(
                detection_array
            )

            # -------------------------------------------------
            # 5. 发布 reCamera 原始 JPEG
            # -------------------------------------------------

            if not image_base64:
                return

            image_bytes = base64.b64decode(
                image_base64
            )

            image_msg = CompressedImage()
            image_msg.header = detection_array.header
            image_msg.format = "jpeg"
            image_msg.data = image_bytes

            self.image_publisher.publish(
                image_msg
            )

        except Exception as e:
            self.get_logger().error(
                f"Failed to process WebSocket message: {e}"
            )

    def on_error(self, ws, error):
        """WebSocket 出错。"""

        self.get_logger().error(
            f"WebSocket error: {error}"
        )

    def on_close(
        self,
        ws,
        close_status_code,
        close_msg,
    ):
        """WebSocket 断开。"""

        self.get_logger().warn(
            "WebSocket disconnected"
        )


def main(args=None):
    rclpy.init(args=args)

    node = ReCameraVisionNode()

    if not node.is_configured:
        node.destroy_node()
        rclpy.shutdown()
        return

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
