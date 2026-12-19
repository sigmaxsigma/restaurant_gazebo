import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg = get_package_share_directory('restaurant_gazebo')
    return LaunchDescription([
        # المطعم الخارجي + الروبوت
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(pkg, 'launch', 'waiter_ext.launch.py'))),
        # بناء الخريطة
        Node(package='slam_toolbox', executable='async_slam_toolbox_node',
             parameters=[{'use_sim_time': True, 'base_frame': 'base_footprint',
                          'odom_frame': 'odom', 'map_frame': 'map',
                          'scan_topic': '/scan', 'resolution': 0.05}],
             output='screen'),
        # العرض
        Node(package='rviz2', executable='rviz2', output='screen'),
    ])
