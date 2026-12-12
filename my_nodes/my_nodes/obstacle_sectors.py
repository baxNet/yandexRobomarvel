"""
по данным /scan вычисляет наименьшее конечное расстояние в четырёх секторах системы координат корпуса 
спереди (от −45 до +45 градусов), слева (от +45 до +135), сзади (от +135 до −135 через ±180) и справа (от −135 до −45)
и публикует Float32MultiArray из четырёх чисел в порядке [перед, лево, зад, право] в топик /obstacle_sectors

"""


import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Float32MultiArray

LIDAR_YAW = 1.57  # поворот системы координат lidar относительно base_link (robot.urdf)


class ClosestObstacle(Node):
    def __init__(self):
        super().__init__("obstacle_sectors")

        self.scan_sub = self.create_subscription(
            LaserScan, "/scan", self.scan_callback, 10
        )
        self.pub = self.create_publisher(Float32MultiArray, "/obstacle_sectors", 10)

        self.last = None  # (расстояние, угол) из последнего скана, для журнала
        self.timer = self.create_timer(1.0, self.report)
        self.get_logger().info("obstacle_sectors запущен, ожидание данных /scan")


    def scan_callback(self, msg: LaserScan):
        # Индексы: 0 - перед, 1 - лево, 2 - зад, 3 - право
        min_dists = [None, None, None, None]

        for i, r in enumerate(msg.ranges):
            if not math.isfinite(r):
                continue

            ray_angle = msg.angle_min + i * msg.angle_increment
            body_angle = ray_angle + LIDAR_YAW
            body_angle = math.atan2(math.sin(body_angle), math.cos(body_angle))
            angle_deg = math.degrees(body_angle)

            if -45.0 <= angle_deg < 45.0:
                sector = 0  # перед
            elif 45.0 <= angle_deg < 135.0:
                sector = 1  # лево
            elif -135.0 <= angle_deg < -45.0:
                sector = 3  # право
            else:
                sector = 2  # зад (от +135 до 180 и от -180 до -135)

            if min_dists[sector] is None or r < min_dists[sector]:
                min_dists[sector] = r

        result = [float(d) if d is not None else -1.0 for d in min_dists]

        out = Float32MultiArray()
        out.data = result
        self.pub.publish(out)
        self.last = result


    def report(self):
        if self.last is None:
            return
        front, left, back, right = self.last
        self.get_logger().info(
            f"сектора (м) - перед: {front:.2f}, лево: {left:.2f}, зад: {back:.2f}, право: {right:.2f}"
        )



def main():
    rclpy.init()
    node = ClosestObstacle()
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
