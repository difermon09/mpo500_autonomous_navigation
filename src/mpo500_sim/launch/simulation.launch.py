from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, EnvironmentVariable, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ros_gz_bridge.actions import RosGzBridge


def generate_launch_description():

    sim_package = 'mpo500_sim'
    desc_package = 'mpo500_description'

    urdf_path = PathJoinSubstitution([
        FindPackageShare(desc_package), 'urdf', 'mpo_500.urdf.xacro'
    ])
    bridge_config_path = PathJoinSubstitution([
        FindPackageShare(sim_package), 'config', 'ros2_gz_bridge.yaml'
    ])
    world_path = PathJoinSubstitution([
        FindPackageShare(sim_package), 'worlds', 'warehouse.sdf'
    ])
    gz_sim_launch_path = PathJoinSubstitution([
        FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'
    ])
    gz_spawn_launch_path = PathJoinSubstitution([
        FindPackageShare('ros_gz_sim'), 'launch', 'gz_spawn_model.launch.py'
    ])

    use_sim_time = LaunchConfiguration('use_sim_time')
    urdf = LaunchConfiguration('urdf')
    world = LaunchConfiguration('world')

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
        DeclareLaunchArgument(
            'world',
            default_value=world_path,
            description='Absolute path to the Gazebo world SDF file',
        ),
    ]

    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=[
            EnvironmentVariable('GZ_SIM_RESOURCE_PATH', default_value=''),
            ':',
            PathJoinSubstitution([FindPackageShare(desc_package), '..']),
        ],
    )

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

    ros_gz_bridge = RosGzBridge(
        bridge_name='ros_gz_bridge',
        config_file=bridge_config_path,
        container_name='ros_gz_container',
        create_own_container=True,
        use_composition=True,
    )

    gz_sim_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_sim_launch_path),
        launch_arguments={
            'gz_args': ['-r ', world],
        }.items(),
    )

    gz_spawn_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_spawn_launch_path),
        launch_arguments={
            'world': 'warehouse',
            'topic': '/robot_description',
            'entity_name': 'mp_400',
            'z': '0.1',
        }.items(),
    )

    return LaunchDescription([
        gz_resource_path,
        *declared_arguments,
        robot_state_publisher_node,
        ros_gz_bridge,
        gz_sim_launch,
        gz_spawn_launch,
    ])