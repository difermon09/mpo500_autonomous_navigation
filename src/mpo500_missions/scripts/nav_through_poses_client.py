#!/usr/bin/env python3

import math
import os
import yaml

from ament_index_python.packages import get_package_share_directory

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from action_msgs.msg import GoalStatus
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateThroughPoses


class NavThroughPosesClient(Node):

    def __init__(self):
        super().__init__('nav_through_poses_client')
        self.declare_parameter('missions_file', 'warehouse_missions.yaml')
        self.declare_parameter('mission_name', 'mission_1')

        self._action_client = ActionClient(
            self,
            NavigateThroughPoses,
            'navigate_through_poses'
        )
        self._send_goal_future = None
        self._get_result_future = None
        self._frame_id = 'map'


    def load_mission(self):
        missions_file = self.get_parameter('missions_file').get_parameter_value().string_value
        mission_name = self.get_parameter('mission_name').get_parameter_value().string_value
        missions_path = os.path.join(
            get_package_share_directory('mpo500_missions'),
            'config',
            missions_file
        )

        self.get_logger().info(f'Loading mission from: {missions_path}')

        with open(missions_path, 'r', encoding='utf-8') as file:
            data = yaml.safe_load(file)

        self._frame_id = data.get('frame_id', 'map')
        map_name = data.get('map_name', 'unknown')
        missions = data.get('missions', {})

        if mission_name not in missions:
            available = list(missions.keys())
            raise ValueError(
                f'Mission "{mission_name}" not found in {missions_path}. Available: {available}'
            )

        mission_data = missions[mission_name]
        description = mission_data.get('description', '')
        waypoints = mission_data.get('waypoints', [])

        if not waypoints:
            raise ValueError(f'No waypoints found for mission "{mission_name}" in {missions_path}')

        self.get_logger().info(
            f'Loaded "{mission_name}" ({description}) -> {len(waypoints)} waypoints '
            f'for map "{map_name}" (frame: {self._frame_id})'
        )
        return waypoints
    
    def _create_pose(self, x: float, y: float, yaw: float):
        pose = PoseStamped()
        pose.header.frame_id = self._frame_id
        pose.header.stamp = self.get_clock().now().to_msg()

        pose.pose.position.x = float(x)
        pose.pose.position.y = float(y)
        pose.pose.position.z = 0.0
        
        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = math.sin(yaw / 2.0)
        pose.pose.orientation.w = math.cos(yaw / 2.0)

        return pose

    def build_route(self, points):
        poses = []
        prev_x, prev_y = 0.0, 0.0

        for x, y in points:
            yaw = math.atan2(y - prev_y, x - prev_x)
            poses.append(self._create_pose(x, y, yaw))
            prev_x, prev_y = x, y
        return poses

    def send_waypoints(self, waypoints):
        self.get_logger().info('Waiting action server /navigate_through_poses...')
        self._action_client.wait_for_server()

        goal_msg = NavigateThroughPoses.Goal()
        goal_msg.poses.header.frame_id = 'map'
        goal_msg.poses.header.stamp = self.get_clock().now().to_msg()
        goal_msg.poses.goals = waypoints

        self.get_logger().info('Sending waypoints...')
        self._send_goal_future = self._action_client.send_goal_async(goal_msg, self.feedback_callback)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Server rejected the route')
            rclpy.shutdown()
            return

        self.get_logger().info('Route accepted. Initializing navigation...')
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def feedback_callback(self, feedback_msg):
        fb = feedback_msg.feedback
        if fb.distance_remaining <= 0.0:
            return

        self.get_logger().info(
            f'Remaining waypoints: {fb.number_of_poses_remaining} | '
            f'Remaining distance: {round(fb.distance_remaining,2)} m',
            throttle_duration_sec=5.0
        )

    def get_result_callback(self, future):
        status = future.result().status

        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('Route completed successfully.')
        elif status == GoalStatus.STATUS_ABORTED:
            self.get_logger().error('Navigation was aborted by Nav2.')
        elif status == GoalStatus.STATUS_CANCELED:
            self.get_logger().warn('Navigation was canceled.')
        else:
            self.get_logger().info(f'Navigation finished with status: {status}')

        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    node = NavThroughPosesClient()

    try:
        points = node.load_mission()
        poses = node.build_route(points)
        node.send_waypoints(poses)
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        node.get_logger().error(f'Failed to start mission: {e}')
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()