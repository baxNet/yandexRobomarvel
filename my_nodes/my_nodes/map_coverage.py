"""
map_coverage - счётчик исследованной площади карты.

Читает /map (nav_msgs/OccupancyGrid), считает клетки, о которых карта уже
что-то знает (значение не -1), и публикует площадь в квадратных метрах
(Float32) в /map_coverage, а также свободную и занятую площади
(Float32MultiArray) в /map_areas.
"""

import rclpy
from nav_msgs.msg import OccupancyGrid
from rclpy.node import Node
from rclpy.qos import (
    DurabilityPolicy,
    HistoryPolicy,
    QoSProfile,
    ReliabilityPolicy,
)
from std_msgs.msg import Float32, Float32MultiArray


class MapCoverage(Node):
    def __init__(self):
        super().__init__("map_coverage")
        qos = QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )
        self.map_sub = self.create_subscription(
            OccupancyGrid, "/map", self.map_callback, qos
        )
        self.pub = self.create_publisher(Float32, "/map_coverage", 10)
        self.areas_pub = self.create_publisher(Float32MultiArray, "/map_areas", 10)
        self.get_logger().info("map_coverage запущен, ожидание карты")

    def map_callback(self, msg: OccupancyGrid):
        known = 0
        free_cells = 0
        occupied_cells = 0

        for cell in msg.data:
            if cell != -1:
                known += 1
            if cell == 0:
                free_cells += 1
            elif cell == 100:
                occupied_cells += 1

        cell_area = msg.info.resolution * msg.info.resolution
        area = known * cell_area
        free_area = free_cells * cell_area
        occupied_area = occupied_cells * cell_area

        out = Float32()
        out.data = float(area)
        self.pub.publish(out)

        areas_out = Float32MultiArray()
        areas_out.data = [float(free_area), float(occupied_area)]
        self.areas_pub.publish(areas_out)

        self.get_logger().info(
            f"исследовано: {area:.1f} кв. м "
            f"(свободно: {free_area:.1f} кв. м, занято: {occupied_area:.1f} кв. м; "
            f"{known} клеток из {msg.info.width * msg.info.height})"
        )


def main():
    rclpy.init()
    node = MapCoverage()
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