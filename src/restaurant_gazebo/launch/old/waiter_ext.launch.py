import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EnvironmentVariable, LaunchConfiguration
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg = get_package_share_directory('restaurant_gazebo')
    gazebo = get_package_share_directory('gazebo_ros')
    repo = os.path.expanduser('~/Gazebo-Worlds')
    world = os.path.join(repo, 'world', 'restaurant.world')
    models = os.path.join(repo, 'model')
    plugins = os.path.join(repo, 'build')
    desc = xacro.process_file(os.path.join(pkg, 'urdf', 'waiter_robot.urdf.xacro')).toxml()
    x = LaunchConfiguration('x'); y = LaunchConfiguration('y')
    z = LaunchConfiguration('z'); yaw = LaunchConfiguration('yaw')
    return LaunchDescription([
        DeclareLaunchArgument('x', default_value='6.0'),
        DeclareLaunchArgument('y', default_value='3.0'),
        DeclareLaunchArgument('z', default_value='0.2'),
        DeclareLaunchArgument('yaw', default_value='0.0'),
        SetEnvironmentVariable('GAZEBO_MODEL_PATH',
            [EnvironmentVariable('GAZEBO_MODEL_PATH', default_value=''), ':', models]),
        SetEnvironmentVariable('GAZEBO_PLUGIN_PATH',
            [EnvironmentVariable('GAZEBO_PLUGIN_PATH', default_value=''), ':', plugins]),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gazebo, 'launch', 'gazebo.launch.py')),
            launch_arguments={'world': world}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': desc, 'use_sim_time': True}], output='screen'),
        Node(package='gazebo_ros', executable='spawn_entity.py',
             arguments=['-topic', 'robot_description', '-entity', 'waiter',
                        '-x', x, '-y', y, '-z', z, '-Y', yaw], output='screen'),
    ])
