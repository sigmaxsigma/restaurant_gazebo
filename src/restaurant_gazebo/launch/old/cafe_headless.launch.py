import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg = get_package_share_directory('restaurant_gazebo')
    gazebo = get_package_share_directory('gazebo_ros')
    world = os.path.join(pkg, 'worlds', 'restaurant.world')
    models = os.path.expanduser('~/gazebo_models') + ':/usr/share/gazebo-11/models'
    desc = xacro.process_file(os.path.join(pkg, 'urdf', 'waiter_robot.urdf.xacro')).toxml()
    return LaunchDescription([
        SetEnvironmentVariable('GAZEBO_MODEL_PATH', models),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gazebo, 'launch', 'gzserver.launch.py')),
            launch_arguments={'world': world}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': desc, 'use_sim_time': True}], output='screen'),
        Node(package='gazebo_ros', executable='spawn_entity.py',
             arguments=['-topic', 'robot_description', '-entity', 'waiter',
                        '-x', '2.5', '-y', '0.0', '-z', '0.1'], output='screen'),
    ])
