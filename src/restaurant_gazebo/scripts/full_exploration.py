#!/usr/bin/env python3
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import math

# نقاط جوه المطعم الفعلي (من -6 لـ +6 في x، من -5 لـ +5 في y)
WAYPOINTS = [
    # المركز
    (0, 0, 0),
    # الممر الرئيسي (y=0)
    (-4, 0, math.pi),
    (4, 0, 0),
    # حول الطاولات (y=±3)
    (-3, 3, 0),
    (0, 3, 0),
    (3, 3, 0),
    (-3, -3, 0),
    (0, -3, 0),
    (3, -3, 0),
    # الأركان (جوه الحدود)
    (-5, 4, math.pi/4),
    (5, 4, -math.pi/4),
    (-5, -4, -math.pi/4),
    (5, -4, math.pi/4),
    # رجوع للمركز
    (0, 0, 0),
]

class FullExploration(Node):
    def __init__(self):
        super().__init__('full_exploration')
        self.ac = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.current_point = 0

    def send_goal(self, x, y, theta):
        self.ac.wait_for_server()
        goal = NavigateToPose.Goal()
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.orientation.z = math.sin(theta / 2)
        pose.pose.orientation.w = math.cos(theta / 2)
        goal.pose = pose

        self.get_logger().info(f'Going to point {self.current_point}: ({x}, {y})')
        future = self.ac.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)

        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warn('Goal rejected, skipping')
            return False

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info(f'Arrived at point {self.current_point}')
        return True

def main():
    rclpy.init()
    explorer = FullExploration()
    
    for i, (x, y, theta) in enumerate(WAYPOINTS):
        explorer.current_point = i
        success = explorer.send_goal(x, y, theta)
        if not success:
            explorer.get_logger().warn(f'Skipped point {i}')
        rclpy.spin_once(explorer, timeout_sec=0.1)
    
    explorer.get_logger().info('🎉 FULL EXPLORATION COMPLETE!')
    explorer.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
