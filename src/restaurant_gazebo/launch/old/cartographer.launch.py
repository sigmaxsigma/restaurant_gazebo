import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg = get_package_share_directory('restaurant_gazebo')
    cartographer = get_package_share_directory('cartographer_ros')
    
    return LaunchDescription([
        Node(package='cartographer_ros', executable='cartographer_node',
             parameters=[{'use_sim_time': True}],
             arguments=['-configuration_directory',
                        os.path.join(pkg, 'config'),
                        '-configuration_basename', 'cartographer.lua'],
             output='screen'),
        Node(package='cartographer_ros', executable='cartographer_occupancy_grid_node',
             parameters=[{'use_sim_time': True, 'resolution': 0.05}],
             output='screen'),
    ])
