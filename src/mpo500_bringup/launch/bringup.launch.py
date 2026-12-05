from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node


def generate_launch_description():

    rviz_config_path = PathJoinSubstitution([
        FindPackageShare('mpo500_bringup'), "rviz", "bringup.rviz"
    ])
    
    use_sim_time = LaunchConfiguration('use_sim_time')
    missions_file = LaunchConfiguration('missions_file')
    mission_name = LaunchConfiguration('mission_name')

    declared_arguments = [
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock',
        ),
        DeclareLaunchArgument(
            'missions_file',
            default_value='warehouse_missions.yaml',
            description='Mission YAML file name inside mpo500_missions/config',
        ),
        DeclareLaunchArgument(
            'mission_name',
            default_value='mission_1',
            description='Name of the mission to execute',
        ),
    ]

    simulation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('mpo500_sim'), 'launch', 'simulation.launch.py'
            ])
        )
    )

    localization_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('mpo500_navigation'), 'launch', 'localization.launch.py'
            ])
        ),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )

    navigation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([
                FindPackageShare('mpo500_navigation'), 'launch', 'navigation.launch.py'
            ])
        ),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )
    
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path],
        parameters=[{'use_sim_time': use_sim_time}],
    )

    mission_client_node = Node(
        package='mpo500_missions',
        executable='nav_through_poses_client.py',
        name='nav_through_poses_client',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'missions_file': missions_file,
            'mission_name': mission_name,
        }],
    )
    
    delayed_rviz = TimerAction(period=5.0, actions=[rviz_node])
    delayed_client = TimerAction(period=12.0, actions=[mission_client_node])

    return LaunchDescription([
        *declared_arguments,
        simulation_launch,
        localization_launch,
        navigation_launch,
        delayed_rviz,
        delayed_client,
    ])