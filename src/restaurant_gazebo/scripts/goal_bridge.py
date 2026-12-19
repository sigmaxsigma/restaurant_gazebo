#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose


class GoalBridge(Node):
    """Bridge RViz 2D Goal Pose (/goal_pose topic) to Nav2 NavigateToPose action."""

    def __init__(self):
        super().__init__('goal_bridge')
        self._client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self._sub = self.create_subscription(PoseStamped, '/goal_pose', self._on_goal, 10)
        self._goal_handle = None
        self.get_logger().info('Goal bridge ready: /goal_pose -> navigate_to_pose action')

    def _on_goal(self, msg: PoseStamped):
        if not self._client.wait_for_server(timeout_sec=2.0):
            self.get_logger().error('NavigateToPose action server not available')
            return

        goal = NavigateToPose.Goal()
        goal.pose = msg
        if not goal.pose.header.frame_id:
            goal.pose.header.frame_id = 'map'

        self.get_logger().info(
            f'Sending goal: x={goal.pose.pose.position.x:.2f} y={goal.pose.pose.position.y:.2f} frame={goal.pose.header.frame_id}'
        )

        send_future = self._client.send_goal_async(goal, feedback_callback=self._on_feedback)
        send_future.add_done_callback(self._on_goal_response)

    def _on_goal_response(self, future):
        self._goal_handle = future.result()
        if not self._goal_handle.accepted:
            self.get_logger().warn('Goal rejected by Nav2')
            return
        self.get_logger().info('Goal accepted by Nav2')
        result_future = self._goal_handle.get_result_async()
        result_future.add_done_callback(self._on_result)

    def _on_feedback(self, feedback_msg):
        fb = feedback_msg.feedback
        # keep quiet; Nav2 already logs
        _ = fb

    def _on_result(self, future):
        status = future.result().status
        self.get_logger().info(f'Navigation finished with status: {status}')


def main(args=None):
    rclpy.init(args=args)
    node = GoalBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
