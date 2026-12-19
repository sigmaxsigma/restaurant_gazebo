#!/usr/bin/env python3
"""Drive the dynamic obstacle cart with a slow, bounded sinusoidal velocity.

The cart model in worlds/restaurant.world uses Gazebo's planar_move plugin,
which subscribes to /dynamic_obstacle/cmd_vel. This node makes the cart a real
moving obstacle for SLAM, AMCL and Nav2 without changing the restaurant layout.
"""

import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


class DynamicObstacleDriver(Node):
    def __init__(self):
        super().__init__('dynamic_obstacle_driver')
        self.publisher_ = self.create_publisher(Twist, '/dynamic_obstacle/cmd_vel', 10)
        self.start_time_ns = self.get_clock().now().nanoseconds
        self.timer = self.create_timer(0.1, self.tick)
        self.get_logger().info('Dynamic obstacle cart driver started.')

    def tick(self):
        now_ns = self.get_clock().now().nanoseconds
        elapsed = (now_ns - self.start_time_ns) * 1e-9
        # Period 14 s, amplitude 0.20 m/s -> about +/- 0.45 m of travel.
        cmd = Twist()
        cmd.linear.x = 0.20 * math.sin(2.0 * math.pi * elapsed / 14.0)
        cmd.angular.z = 0.0
        self.publisher_.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = DynamicObstacleDriver()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
