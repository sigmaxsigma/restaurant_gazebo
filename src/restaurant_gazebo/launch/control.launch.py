"""ros2_control + noisy encoders + robot_localization EKF + dynamic obstacle."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory('restaurant_gazebo')
    controllers_yaml = os.path.join(pkg, 'params', 'controllers.yaml')

    joint_state_broadcaster_spawner = Node(
        package='controller_manager',
        executable='spawner',
        name='joint_state_broadcaster_spawner',
        arguments=[
            'joint_state_broadcaster',
            '--controller-manager', '/controller_manager',
            '--controller-manager-timeout', '60',
            '--switch-timeout', '60',
        ],
        output='screen',
    )

    diff_drive_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        name='diff_drive_controller_spawner',
        arguments=[
            'diff_drive_controller',
            '--controller-manager', '/controller_manager',
            '--controller-manager-timeout', '60',
            '--switch-timeout', '60',
            '--param-file', controllers_yaml,
        ],
        output='screen',
    )

    # Avoid controller switch lock contention: activate the broadcaster first.
    delay_diff_drive_spawner = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=joint_state_broadcaster_spawner,
            on_exit=[diff_drive_controller_spawner],
        )
    )

    noisy_encoder_node = Node(
        package='restaurant_gazebo',
        executable='noisy_encoder_node',
        name='noisy_encoder_node',
        output='screen',
        parameters=[{'use_sim_time': True}],
    )

    ekf_filter_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[
            os.path.join(pkg, 'params', 'ekf.yaml'),
            {'use_sim_time': True},
        ],
    )

    dynamic_obstacle_driver = Node(
        package='restaurant_gazebo',
        executable='dynamic_obstacle_driver.py',
        name='dynamic_obstacle_driver',
        output='screen',
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([
        joint_state_broadcaster_spawner,
        delay_diff_drive_spawner,
        noisy_encoder_node,
        ekf_filter_node,
        dynamic_obstacle_driver,
    ])
