import os
import re

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro


def generate_launch_description():
    pkg = get_package_share_directory('restaurant_gazebo')
    gazebo = get_package_share_directory('gazebo_ros')
    world = os.path.join(pkg, 'worlds', 'restaurant.world')
    controllers_yaml = os.path.join(pkg, 'params', 'controllers.yaml')
    desc = xacro.process_file(
        os.path.join(pkg, 'urdf', 'waiter_robot.urdf.xacro'),
        mappings={
            'use_ros2_control': 'true',
            'controllers_yaml': controllers_yaml,
        },
    ).toxml()

    # gazebo_ros2_control passes robot_description as a ROS parameter override.
    # Comments containing ':' or '--' break rcl's argument parser, so strip all
    # XML comments before publishing the description (ROS issue #295).
    desc = re.sub(r'<!--.*?-->', '', desc, flags=re.S)

    gui = LaunchConfiguration('gui')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='Start Gazebo client (GUI)'),
        # Default spawn at map/origin-friendly pose to avoid map<->world offset confusion.
        # You can still override x/y/yaw.
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gazebo, 'launch', 'gazebo.launch.py')),
            launch_arguments={
                'world': world,
                'gui': gui,
                'verbose': 'false',
            }.items()),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': desc, 'use_sim_time': True}],
            output='screen'),

        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-topic', 'robot_description',
                '-entity', 'waiter',
                '-x', LaunchConfiguration('x'),
                '-y', LaunchConfiguration('y'),
                '-z', '0.05',
                '-Y', LaunchConfiguration('yaw'),
            ],
            output='screen'),

        # Give the Gazebo ros2_control system time to create /controller_manager.
        TimerAction(
            period=4.0,
            actions=[IncludeLaunchDescription(
                PythonLaunchDescriptionSource(
                    os.path.join(pkg, 'launch', 'control.launch.py'))
            )]),

        # Filter raw LiDAR to remove self-hits and mask rear body sector, publish clean /scan.
        Node(
            package='restaurant_gazebo',
            executable='filter_scan.py',
            name='scan_filter',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'input_topic': '/scan_raw',
                'output_topic': '/scan',
                'min_range': 0.25,
                'rear_mask_angle': 1.75,
            }]),
    ])
