"""odom_error - расхождение между рассчитанной и истинной позой робота.

Подписывается на /wheel_odom и /sim/ground_truth, запоминает последние
позы и раз в секунду публикует расстояние между ними в /odom_error.

Топик /sim/ground_truth есть только в симуляции. Ноду wheel_odometry
запускают со стартовой позой мира (-p start_x:=1.0 -p start_y:=1.0),
иначе число покажет разницу точек отсчёта вместо расхождения поз.
"""

import math

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import Float32

def quat_to_yaw(q) -> float:
    """Извлекает угол поворота (yaw) в радианах из кватерниона для плоского движения."""
    return 2.0 * math.atan2(q.z, q.w)

def normalize_angle_deg(angle_deg: float) -> float:
    """Приводит угол в градусах к диапазону [-180, 180]."""
    return (angle_deg + 180.0) % 360.0 - 180.0

class OdomError(Node):
    def __init__(self):
        super().__init__("odom_error")

        # None означает, что сообщений из этого топика ещё не приходило
        self.odom_pose = None
        self.truth_pose = None

        self.odom_sub = self.create_subscription(
            Odometry, "/wheel_odom", self.on_odom, 10
        )
        self.truth_sub = self.create_subscription(
            Odometry, "/sim/ground_truth", self.on_truth, 10
        )
        self.error_pub = self.create_publisher(Float32, "/odom_error", 10)
        self.yaw_error_pub = self.create_publisher(Float32, "/odom_yaw_error", 10)

        self.timer = self.create_timer(1.0, self.report)

        self.get_logger().info("odom_error запущен, ожидаю обе позы")

    def on_odom(self, msg):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        self.odom_pose = (p.x, p.y, quat_to_yaw(q))

    def on_truth(self, msg):
        p = msg.pose.pose.position
        q = msg.pose.pose.orientation
        self.truth_pose = (p.x, p.y, quat_to_yaw(q))

    def report(self):
        if self.odom_pose is None or self.truth_pose is None:
            return

        dx = self.truth_pose[0] - self.odom_pose[0]
        dy = self.truth_pose[1] - self.odom_pose[1]
        pos_error = math.hypot(dx, dy)

        out_pos = Float32()
        out_pos.data = float(pos_error)
        self.error_pub.publish(out_pos)

        dyaw_rad = self.truth_pose[2] - self.odom_pose[2]
        dyaw_deg = normalize_angle_deg(math.degrees(dyaw_rad))

        out_yaw = Float32()
        out_yaw.data = float(dyaw_deg)
        self.yaw_error_pub.publish(out_yaw)

        self.get_logger().info(
            f"расхождение: {pos_error:.3f} м, курс: {dyaw_deg:.2f} градусов"
        )


def main():
    rclpy.init()
    node = OdomError()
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
