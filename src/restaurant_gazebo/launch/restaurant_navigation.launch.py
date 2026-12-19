import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetRemap


def generate_launch_description():
    """Navigation mode: Gazebo + robot + map_server + amcl + Nav2 + RViz.
    IMPORTANT: do NOT run slam_toolbox here. AMCL provides localization on a saved map."""
    pkg = get_package_share_directory('restaurant_gazebo')
    nav2_bringup = get_package_share_directory('nav2_bringup')

    nav2_params = os.path.join(pkg, 'params', 'nav2_params.yaml')
    rviz_config = os.path.join(pkg, 'rviz', 'restaurant.rviz')
    default_map = os.path.join(pkg, 'maps', 'restaurant_map.yaml')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true', description='Start RViz visualization'),
        # Default spawn at 0,0 to match map origin / AMCL initial pose.
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        DeclareLaunchArgument('map', default_value=default_map,
                              description='Full path to map yaml file'),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(pkg, 'launch', 'restaurant_sim.launch.py')),
            launch_arguments={
                'gui': LaunchConfiguration('gui'),
                'x': LaunchConfiguration('x'),
                'y': LaunchConfiguration('y'),
                'yaw': LaunchConfiguration('yaw'),
            }.items()),

        # Nav2 Humble's final velocity topic is /cmd_vel (geometry_msgs/Twist).
        # diff_drive_controller with use_stamped_vel:=false listens on its
        # /cmd_vel_unstamped topic, so remap the Nav2 output once here.
        GroupAction(actions=[
            SetRemap(src='/cmd_vel', dst='/diff_drive_controller/cmd_vel_unstamped'),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(os.path.join(nav2_bringup, 'launch', 'bringup_launch.py')),
                launch_arguments={
                    'use_sim_time': 'true',
                    'slam': 'False',
                    'map': LaunchConfiguration('map'),
                    'params_file': nav2_params,
                    'autostart': 'true',
                }.items()),
        ]),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', rviz_config],
            parameters=[{'use_sim_time': True}],
            condition=IfCondition(LaunchConfiguration('rviz'))),

        # Bridge RViz "2D Goal Pose" (/goal_pose topic) to Nav2 action
        Node(
            package='restaurant_gazebo',
            executable='goal_bridge.py',
            name='goal_bridge',
            output='screen',
            parameters=[{'use_sim_time': True}]),
    ])
