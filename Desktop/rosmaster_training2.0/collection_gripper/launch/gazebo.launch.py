#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # Get the launch directory
    pkg_share = FindPackageShare(package='collection_gripper').find('collection_gripper')
    
    urdf_dir = PathJoinSubstitution([pkg_share, 'urdf'])
    
    # Declare launch arguments
    use_sim_time_arg = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='true',
        description='Use simulated time'
    )
    
    gui_arg = DeclareLaunchArgument(
        name='gui',
        default_value='true',
        description='Start Gazebo GUI'
    )
    
    return LaunchDescription([
        use_sim_time_arg,
        gui_arg,
        
        # Start Gazebo server
        ExecuteProcess(
            cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_init.so', '-s', 'libgazebo_ros_factory.so'],
            output='screen'
        ),
        
        # Node: robot_state_publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[
                {
                    'robot_description': open(
                        PathJoinSubstitution([urdf_dir, 'collection_gripper.urdf']).perform(None)
                    ).read(),
                    'use_sim_time': LaunchConfiguration('use_sim_time'),
                }
            ],
            arguments=[PathJoinSubstitution([urdf_dir, 'collection_gripper.urdf'])]
        ),
        
        # Node: spawn_entity (spawn model in Gazebo)
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-entity', 'collection_gripper',
                '-file', PathJoinSubstitution([urdf_dir, 'collection_gripper.urdf']),
                '-x', '0.15',
                '-y', '0.0',
                '-z', '0.15',
                '-R', '0.0',
                '-P', '0.0',
                '-Y', '0.0'
            ],
            output='screen'
        ),
        
        # Node: joint_state_publisher
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            parameters=[
                {'use_sim_time': LaunchConfiguration('use_sim_time')},
            ]
        ),
    ])
