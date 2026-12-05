from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    package_name = 'mpo500_description'

    urdf_path = PathJoinSubstitution([
        FindPackageShare(package_name), 'urdf', 'mpo_500.urdf.xacro'
    ])
    rviz_config_path = PathJoinSubstitution([
        FindPackageShare(package_name), 'rviz', 'rviz_config.rviz'
    ])

    use_sim_time = LaunchConfiguration('use_sim_time')
    urdf = LaunchConfiguration('urdf')

    declared_arguments = [
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock',
        ),
        DeclareLaunchArgument(
            'urdf',
            default_value=urdf_path,
            description='Absolute path to the robot URDF/Xacro file',
        ),
    ]

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': Command(['xacro ', urdf]),
            'use_sim_time': use_sim_time,
            'publish_frequency': 100.0,
        }],
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path],
        parameters=[{'use_sim_time': use_sim_time}],
    )

    return LaunchDescription([
        *declared_arguments,
        robot_state_publisher_node,
        rviz_node,
    ])