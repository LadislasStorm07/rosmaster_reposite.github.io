#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    # Get the launch directory
    pkg_share = FindPackageShare(package='collection_gripper').find('collection_gripper')
    
    urdf_dir = PathJoinSubstitution([pkg_share, 'urdf'])
    rviz_dir = PathJoinSubstitution([pkg_share, 'rviz', 'display.rviz'])
    
    # Declare arguments
    urdf_model_arg = DeclareLaunchArgument(
        name='model',
        default_value=str(PathJoinSubstitution([urdf_dir, 'collection_gripper.urdf'])),
        description='Absolute path to robot URDF file'
    )
    
    use_sim_time_arg = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='false',
        description='Use simulated time'
    )
    
    return LaunchDescription([
        urdf_model_arg,
        use_sim_time_arg,
        
        # Node: robot_state_publisher
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[
                {'robot_description': open(PathJoinSubstitution([urdf_dir, 'collection_gripper.urdf'])).read()},
                {'use_sim_time': LaunchConfiguration('use_sim_time')},
            ],
            arguments=[LaunchConfiguration('model')]
        ),
        
        # Node: joint_state_publisher_gui
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            parameters=[
                {'use_sim_time': LaunchConfiguration('use_sim_time')},
            ]
        ),
        
        # Node: rviz2
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_dir],
            parameters=[
                {'use_sim_time': LaunchConfiguration('use_sim_time')},
            ]
        ),
    ])
