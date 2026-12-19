#!/usr/bin/env python3
"""Drive a slow, deterministic sweep while slam_toolbox builds the map.

The sequence deliberately stays inside the central aisle. From the origin and
from x=1.5 m, the 8 m LiDAR sees the outer walls, kitchen, booths and tables,
so a full 360-degree scan at two positions captures the whole restaurant
without colliding with the moving obstacle near x=2.5 m.
"""

import time

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


# (linear x m/s, angular z rad/s, duration s)
SEQUENCE = [
    (0.0, 0.20, 31.5),   # full 360-degree scan at the starting pose
    (0.15, 0.0, 10.0),   # advance 1.5 m along the central aisle
    (0.0, 0.20, 31.5),   # full 360-degree scan from the second pose
    (0.0, 0.0, 3.0),     # settle before saving the map
]


def main():
    rclpy.init()
    node = Node('slam_explore')
    publisher = node.create_publisher(
        Twist, '/diff_drive_controller/cmd_vel_unstamped', 10)
    node.get_logger().info('Starting deterministic SLAM exploration sweep.')

    try:
        for linear, angular, duration in SEQUENCE:
            message = Twist()
            message.linear.x = linear
            message.angular.z = angular
            started = time.monotonic()
            while time.monotonic() - started < duration and rclpy.ok():
                publisher.publish(message)
                rclpy.spin_once(node, timeout_sec=0.05)
                time.sleep(0.05)
        node.get_logger().info('SLAM exploration sweep complete.')
    finally:
        stop = Twist()
        for _ in range(10):
            publisher.publish(stop)
            time.sleep(0.05)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
