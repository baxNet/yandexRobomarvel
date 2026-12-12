import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class Listener(Node):
    def __init__(self):
        super().__init__("sensor_average")
        self.sub = self.create_subscription(Float32, "/my_sensor", self.on_message, 10)
        self.pub = self.create_publisher(Float32, "/my_sensor_avg", 10)
        self.avg = 0.0
        self.data = []

    def calculation_of_the_average(self):
        self.avg = sum(self.data) / len(self.data)

    def on_message(self, msg):
        self.data.append(msg.data)
        self.calculation_of_the_average()
        self.get_logger().info(f"{self.avg}")
        msg2 = Float32()
        msg2.data = self.avg
        self.pub.publish(msg2)



def main():
    rclpy.init()
    node = Listener()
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