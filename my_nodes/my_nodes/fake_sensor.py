import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
import random


class Talker(Node):
    def __init__(self):
        super().__init__("fake_sensor")
        self.pub = self.create_publisher(Float32, "/my_sensor", 10)
        self.timer = self.create_timer(1/5, self.on_timer)

    def on_timer(self):
        msg = Float32()
        msg.data = 25.0 + random.uniform(-3.0, 3.0)
        self.pub.publish(msg)
        self.get_logger().info(f"{msg.data:.2f}")


def main():
    rclpy.init()
    node = Talker()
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
