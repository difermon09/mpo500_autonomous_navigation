from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    package_name = 'mpo500_navigation'

    rviz_path = PathJoinSubstitution([
        FindPackageShare(package_name), 'rviz', 'slam.rviz'
    ])
    slam_params_path = PathJoinSubstitution([
        FindPackageShare(package_name), 'config', 'slam_toolbox.yaml'
    ])
    slam_launch_path = PathJoinSubstitution([
        FindPackageShare('slam_toolbox'), 'launch', 'online_sync_launch.py'
    ])

    use_sim_time = LaunchConfiguration('use_sim_time')
    rviz_config = LaunchConfiguration('rviz_config')
    slam_params_file = LaunchConfiguration('slam_params_file')

    declared_arguments = [
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock',
        ),
        DeclareLaunchArgument(
            'rviz_config',
            default_value=rviz_path,
            description='Absolute path to the RViz2 configuration file',
        ),
        DeclareLaunchArgument(
            'slam_params_file',
            default_value=slam_params_path,
            description='Absolute path to the slam_toolbox parameters file',
        ),
    ]

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_launch_path),
        launch_arguments={
            'use_sim_time': use_sim_time,
            'slam_params_file': slam_params_file,
        }.items(),
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': use_sim_time}],
    )

    return LaunchDescription([
        *declared_arguments,
        slam_launch,
        rviz_node,
    ])