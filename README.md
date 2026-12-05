<div align="center">

# 🤖 mpo500_autonomous_navigation

**Autonomous navigation, SLAM mapping, and waypoint mission execution for the omnidirectional Neobotix MPO-500 in ROS 2 & Gazebo Sim.**

[![ROS 2](https://img.shields.io/badge/ROS_2-Lyrical-22314E?style=for-the-badge&logo=ros&logoColor=white)](https://docs.ros.org/en/lyrical/)
[![Gazebo](https://img.shields.io/badge/Gazebo-Sim-FF6B00?style=for-the-badge&logo=gazebo&logoColor=white)](https://gazebosim.org/)
[![Nav2](https://img.shields.io/badge/Navigation-Nav2-009688?style=for-the-badge)](https://navigation.ros.org/)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-26.04-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg?style=for-the-badge)](LICENSE)

<br>

<img src="media/autonomous_navigation.png" alt="MPO-500 Autonomous Navigation in Gazebo and RViz2" width="850"/>
<br>
<em>MPO-500 executing an autonomous multi-waypoint mission in Gazebo Sim and RViz2.</em>

</div>


## 🏗️ Workspace Architecture

The project is modularly structured into five independent packages:

| Package | Description |
| :--- | :--- |
| **`mpo500_description`** | Parametric URDF/Xacro model of the MPO-500, Mecanum wheel and SICK nanoScan3 LiDAR macros, 3D meshes, and RViz2 visualization. |
| **`mpo500_sim`** | Gazebo Sim simulation environment, `ros_gz_bridge` configuration, and robot spawning. |
| **`mpo500_navigation`** | `slam_toolbox` configuration, localization (AMCL), Nav2 navigation stack, and custom Behavior Trees for replanning and recovery. |
| **`mpo500_missions`** | Python action client (`nav_through_poses_client.py`) to execute sequential routes defined in YAML files. |
| **`mpo500_bringup`** | Master orchestration of the complete system through staggered launches. |


## ⚙️ Model and Simulation Features

* **Omnidirectional Kinematics (Mecanum):** Implemented via the `gz-sim-mecanum-drive-system` plugin with anisotropic friction vectors (`fdir1`) oriented relative to `base_footprint` and 100 Hz odometry publishing.
* **360° Perception:** Dual `gpu_lidar` laser scanners (`laser_front` and `laser_rear`) configured at 25 Hz providing full coverage around the chassis.
* **Autonomous Navigation:** Trajectory tracking control with velocity smoothing (`velocity_smoother`) and lifecycle management via `nav2_lifecycle_manager`.


## 📦 Requirements and Installation

### Main Dependencies
* ROS 2 Lyrical (with `robot_state_publisher`, `xacro`, `rviz2`)
* Gazebo Sim (`ros_gz_sim`, `ros_gz_bridge`)
* Navigation2 (`navigation2`, `nav2_bringup`)
* SLAM Toolbox (`slam_toolbox`)

### Building the Workspace

```bash
# Clone the workspace repository
git clone <REPOSITORY_URL>
cd mpo500_autonomous_navigation

# Install ROS dependencies
rosdep install --from-paths src --ignore-src -r -y

# Build the packages
colcon build --symlink-install
source install/setup.bash
```
## 🚀 Execution Modes

### 1. Full System (Simulation + Localization + Nav2 + Mission)

Launches Gazebo, the TF tree, Nav2, RViz2 (with a 5 s delay), and the autonomous mission client (with a 12 s delay):
```bash
ros2 launch mpo500_bringup bringup.launch.py
```

To execute a specific mission defined in `mpo500_missions/config/`:
```bash
ros2 launch mpo500_bringup bringup.launch.py missions_file:=warehouse_missions.yaml mission_name:=mission_1
```

### 2. URDF Model Visualization (RViz2)

Loads only the robot's Xacro description and `robot_state_publisher`:
```bash
ros2 launch mpo500_description display.launch.py
```

### 3. Standalone Gazebo Simulation

Starts the selected world, the ROS-Gazebo bridge, and spawns the robot without the navigation stack:
```bash
ros2 launch mpo500_sim simulation.launch.py
```

### 4. Mapping with SLAM Toolbox

To generate a new map of the environment in online synchronous mode:
```bash
ros2 launch mpo500_navigation slam.launch.py
```

### 5. Standalone Localization and Navigation

If the simulation is already running, they can be launched separately:
```bash
ros2 launch mpo500_navigation localization.launch.py
ros2 launch mpo500_navigation navigation.launch.py
```

## 🎛️ Main Launch Arguments

| Argument | Launch File | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `use_sim_time` | All | `true` | Synchronizes all nodes with the Gazebo simulation clock. |
| `missions_file` | `bringup.launch.py` | `warehouse_missions.yaml` | YAML file with waypoint definitions inside `mpo500_missions/config/`. |
| `mission_name` | `bringup.launch.py` | `mission_1` | Identifier of the mission to be executed by the navigation client. |
| `world` | `simulation.launch.py` | `warehouse.sdf` | Path to the environment SDF file in `mpo500_sim/worlds/`. |
| `params_file` | `navigation.launch.py` | `nav2_params.yaml` | Nav2 parameter configuration file. |

## 📁 Directory Structure
```
src/
├── mpo500_bringup/
│   ├── launch/bringup.launch.py
│   └── rviz/bringup.rviz
├── mpo500_description/
│   ├── launch/display.launch.py
│   ├── rviz/rviz_config.rviz
│   └── urdf/
│       ├── mpo_500.urdf.xacro
│       ├── meshes/
│       └── xacros/
│           ├── mecanum_wheel.xacro
│           └── nanoscan_3.xacro
├── mpo500_missions/
│   ├── config/
│   │   ├── maze_missions.yaml
│   │   └── warehouse_missions.yaml
│   └── scripts/nav_through_poses_client.py
├── mpo500_navigation/
│   ├── behavior_trees/navigate_through_poses_w_replanning_and_recovery.xml
│   ├── config/
│   │   ├── nav2_params.yaml
│   │   └── slam_toolbox.yaml
│   ├── launch/
│   │   ├── localization.launch.py
│   │   ├── navigation.launch.py
│   │   └── slam.launch.py
│   ├── maps/
│   └── rviz/slam.rviz
└── mpo500_sim/
    ├── config/ros2_gz_bridge.yaml
    ├── launch/simulation.launch.py
    └── worlds/
        ├── maze.sdf
        └── warehouse.sdf
```
