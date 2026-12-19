#!/usr/bin/env python3
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped

# نقاط تغطية بتلف بالممرات وحوالين الطاولات (نسبة لنقطة البداية)
COVER = [(0,0),(4,0),(-4,0),(4,4),(4,-4),(-4,4),(-4,-4),(0,4),(0,-4),(0,0)]

class AutoScan(Node):
    def __init__(self):
        super().__init__('auto_scan')
        self.ac = ActionClient(self, NavigateToPose, 'navigate_to_pose')
    def go(self, x, y):
        self.ac.wait_for_server()
        g = NavigateToPose.Goal()
        p = PoseStamped()
        p.header.frame_id = 'map'
        p.header.stamp = self.get_clock().now().to_msg()
        p.pose.position.x = float(x); p.pose.position.y = float(y)
        p.pose.orientation.w = 1.0
        g.pose = p
        self.get_logger().info(f'Scanning point ({x},{y})')
        f = self.ac.send_goal_async(g)
        rclpy.spin_until_future_complete(self, f)
        h = f.result()
        if not h.accepted:
            self.get_logger().warn('goal rejected, skipping'); return
        rf = h.get_result_async()
        rclpy.spin_until_future_complete(self, rf)
        self.get_logger().info('point done')

def main():
    rclpy.init()
    n = AutoScan()
    for x, y in COVER:
        n.go(x, y)
    n.get_logger().info('SCAN COMPLETE')
    n.destroy_node(); rclpy.shutdown()

main()
