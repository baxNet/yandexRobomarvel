"""
читает /wheel_odom, достаёт из кватерниона угол поворота и
публикует его в градусах в свой топик /odom_yaw типом std_msgs/Float32

"""


import math

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Float32

from robomarvel_sim import kinematics as kin



class WheelOdometry(Node):
    def __init__(self):
        super().__init__("odom_yaw")


        self.status_sub = self.create_subscription(
            Odometry, "/wheel_odom", self.on_status, 10
        )
        self.odom_pub = self.create_publisher(Float32, "/odom_yaw", 10)

        self.get_logger().info(
            f"odom_yaw запущен"
        )

    def on_status(self, msg):
        z = msg.pose.pose.orientation.z
        w = msg.pose.pose.orientation.w
        
        yaw = 2 * math.atan2(z, w)

        out_msg = Float32()
        out_msg.data = float(math.degrees(yaw))
        self.odom_pub.publish(out_msg)



def main():
    rclpy.init()
    node = WheelOdometry()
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
