import rclpy
from rclpy.node import Node

class CountdownNode(Node):
    def __init__(self):
        super().__init__("countdown")
        self.ticks = 5
        self.timer = self.create_timer(1.0, self.on_timer)
        self.get_logger().info("Нода countdown успешно запущена")

    def on_timer(self):
        self.get_logger().info(f"{self.ticks}")
        self.ticks -= 1
        if self.ticks <= 0:
            self.timer.destroy()
            self.get_logger().info("Поехали!")

def main():
    rclpy.init()
    node = CountdownNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()