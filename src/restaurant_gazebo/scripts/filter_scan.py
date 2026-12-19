#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


class ScanFilter(Node):
    """Publish a clean /scan for SLAM/Nav2.

    - Removes very-close self-hits.
    - Masks rear angles that can hit the robot body because the lidar is mounted
      on the front of the base (keeps 360 output size but marks masked rays as inf).
    """

    def __init__(self):
        super().__init__('scan_filter')
        self.declare_parameter('input_topic', '/scan_raw')
        self.declare_parameter('output_topic', '/scan')
        self.declare_parameter('min_range', 0.25)
        # Rays with |angle| > rear_mask_angle are considered "behind" the lidar mount
        # and may see the robot body; mask them.
        self.declare_parameter('rear_mask_angle', 1.75)  # ~100 degrees each side (front-facing)

        in_topic = self.get_parameter('input_topic').value
        out_topic = self.get_parameter('output_topic').value
        self.min_range = float(self.get_parameter('min_range').value)
        self.rear_mask_angle = float(self.get_parameter('rear_mask_angle').value)

        self.sub = self.create_subscription(LaserScan, in_topic, self.callback, qos_profile_sensor_data)
        self.pub = self.create_publisher(LaserScan, out_topic, qos_profile_sensor_data)
        self.get_logger().info(
            f'Filtering {in_topic} -> {out_topic} (min_range={self.min_range}, rear_mask_angle={self.rear_mask_angle})'
        )

    def callback(self, msg: LaserScan):
        out = LaserScan()
        out.header = msg.header
        out.angle_min = msg.angle_min
        out.angle_max = msg.angle_max
        out.angle_increment = msg.angle_increment
        out.time_increment = msg.time_increment
        out.scan_time = msg.scan_time
        out.range_min = max(msg.range_min, self.min_range)
        out.range_max = msg.range_max
        out.intensities = msg.intensities

        filtered = []
        angle = msg.angle_min
        for r in msg.ranges:
            # Mask rear sector (self-body) and invalid/too-close readings.
            if abs(angle) > self.rear_mask_angle:
                filtered.append(float('inf'))
            elif not math.isfinite(r) or r <= self.min_range:
                filtered.append(float('inf'))
            else:
                filtered.append(r)
            angle += msg.angle_increment

        out.ranges = filtered
        self.pub.publish(out)


def main(args=None):
    rclpy.init(args=args)
    node = ScanFilter()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
