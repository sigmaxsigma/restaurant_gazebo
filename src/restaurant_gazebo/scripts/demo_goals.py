#!/usr/bin/env python3
"""Publish a sequence of restaurant delivery goals for the demo video."""

import argparse

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node


DEMO_GOALS = [
    (1.5, 0.0),
    (3.0, 0.0),
    (4.5, 0.0),
    (3.0, 0.0),
    (0.5, 0.0),
]


class DemoGoalPublisher(Node):
    def __init__(self):
        super().__init__('demo_goal_publisher')
        self.publisher = self.create_publisher(PoseStamped, '/goal_pose', 10)

    def send(self, x, y):
        msg = PoseStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'map'
        msg.pose.position.x = x
        msg.pose.position.y = y
        msg.pose.orientation.w = 1.0
        self.publisher.publish(msg)
        self.get_logger().info(f'Demo goal: ({x:.2f}, {y:.2f})')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--interval', type=float, default=48.0)
    parser.add_argument('--repeat', type=int, default=1)
    args = parser.parse_args()

    rclpy.init()
    node = DemoGoalPublisher()
    try:
        for _ in range(args.repeat):
            for x, y in DEMO_GOALS:
                node.send(x, y)
                end = node.get_clock().now().nanoseconds + int(args.interval * 1e9)
                while node.get_clock().now().nanoseconds < end and rclpy.ok():
                    rclpy.spin_once(node, timeout_sec=0.2)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
