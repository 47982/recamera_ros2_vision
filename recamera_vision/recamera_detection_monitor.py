import rclpy

from rclpy.node import Node
from vision_msgs.msg import Detection2DArray


class ReCameraDetectionMonitor(Node):

    def __init__(self):
        super().__init__("recamera_detection_monitor")

        self.subscription = self.create_subscription(
            Detection2DArray,
            "/recamera/detections",
            self.handle_detections,
            10,
        )

    def handle_detections(self, detection_array):
        """Print the detection fields useful for a live demo."""

        if not detection_array.detections:
            print("No detections", flush=True)
            return

        detection_blocks = []

        for detection in detection_array.detections:
            if detection.results:
                result = max(
                    detection.results,
                    key=lambda item: item.hypothesis.score,
                )
                label = result.hypothesis.class_id
                confidence = f"{result.hypothesis.score:.2f}"
            else:
                label = "unknown"
                confidence = "n/a"

            center_x = detection.bbox.center.position.x
            center_y = detection.bbox.center.position.y
            width = detection.bbox.size_x
            height = detection.bbox.size_y

            detection_blocks.append(
                "\n".join([
                    f"Detected: {label}",
                    f"Confidence: {confidence}",
                    (
                        "BBox: "
                        f"center=({center_x:.0f}, {center_y:.0f}), "
                        f"size=({width:.0f}, {height:.0f})"
                    ),
                ])
            )

        print(
            "\n\n".join(detection_blocks),
            flush=True,
        )


def main(args=None):
    rclpy.init(args=args)

    node = ReCameraDetectionMonitor()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
