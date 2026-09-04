import cv2
import message_filters
import numpy as np
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import CompressedImage
from vision_msgs.msg import Detection2DArray


class ReCameraDetectionViewer(Node):

    def __init__(self):
        super().__init__("recamera_detection_viewer")

        self.window_name = "reCamera Detection Viewer"
        cv2.namedWindow(
            self.window_name,
            cv2.WINDOW_NORMAL,
        )
        cv2.resizeWindow(
            self.window_name,
            960,
            540,
        )

        self.image_subscriber = message_filters.Subscriber(
            self,
            CompressedImage,
            "/recamera/image/compressed",
        )

        self.detection_subscriber = message_filters.Subscriber(
            self,
            Detection2DArray,
            "/recamera/detections",
        )

        self.synchronizer = message_filters.TimeSynchronizer(
            [
                self.image_subscriber,
                self.detection_subscriber,
            ],
            10,
        )
        self.synchronizer.registerCallback(
            self.process_synchronized_messages
        )

        self.get_logger().info(
            "reCamera Detection Viewer started"
        )

    def process_synchronized_messages(
        self,
        image_msg,
        detection_array,
    ):
        """Display detections for an image with the same timestamp."""

        image_buffer = np.frombuffer(
            image_msg.data,
            dtype=np.uint8,
        )

        frame = cv2.imdecode(
            image_buffer,
            cv2.IMREAD_COLOR,
        )

        if frame is None:
            self.get_logger().warn(
                "Failed to decode compressed reCamera image"
            )
            return

        for detection in detection_array.detections:
            center_x = detection.bbox.center.position.x
            center_y = detection.bbox.center.position.y
            width = detection.bbox.size_x
            height = detection.bbox.size_y

            x1 = int(center_x - width / 2)
            y1 = int(center_y - height / 2)
            x2 = int(center_x + width / 2)
            y2 = int(center_y + height / 2)

            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(frame.shape[1] - 1, x2)
            y2 = min(frame.shape[0] - 1, y2)

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2,
            )

            if not detection.results:
                continue

            result = max(
                detection.results,
                key=lambda item: item.hypothesis.score,
            )
            label = result.hypothesis.class_id
            confidence = result.hypothesis.score
            text = f"{label} {confidence:.2f}"
            text_y = max(20, y1 - 10)

            cv2.putText(
                frame,
                text,
                (x1, text_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

        cv2.imshow(
            self.window_name,
            frame,
        )
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)

    node = ReCameraDetectionViewer()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        cv2.destroyAllWindows()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
