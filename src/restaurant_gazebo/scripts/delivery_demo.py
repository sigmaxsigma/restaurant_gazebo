#!/usr/bin/env python3
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped
import time

class DeliveryDemo(Node):
    def __init__(self):
        super().__init__('delivery_demo')
        self.ac = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
    def send_goal(self, x, y, name):
        self.get_logger().info(f'🚗 Going to {name}: ({x}, {y})')
        goal = NavigateToPose.Goal()
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.orientation.w = 1.0
        goal.pose = pose
        
        self.ac.wait_for_server()
        future = self.ac.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, future)
        
        if future.result().accepted:
            result = future.result().get_result_async()
            rclpy.spin_until_future_complete(self, result)
            self.get_logger().info(f'✅ Arrived at {name}!')
        else:
            self.get_logger().warn(f'❌ Failed to reach {name}')
        
        time.sleep(2)

def main():
    rclpy.init()
    demo = DeliveryDemo()
    
    waypoints = [
        (2.5, 2.5, 'Table 1'),
        (5.5, 2.5, 'Table 2'),
        (4.0, -4.0, 'Bar'),
        (-4.0, 0.0, 'Kitchen'),
        (2.5, 0.0, 'Back to Start'),
    ]
    
    demo.get_logger().info('🎬 Starting delivery demo!')
    for x, y, name in waypoints:
        demo.send_goal(x, y, name)
    
    demo.get_logger().info('🎉 Delivery demo complete!')
    demo.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
