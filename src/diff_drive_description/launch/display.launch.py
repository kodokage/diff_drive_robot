import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    package_path = get_package_share_directory(
        'diff_drive_description'
    )

    urdf_path = os.path.join(
        package_path,
        'urdf',
        'diff_drive_robot.urdf'
    )

    with open(urdf_path, 'r')  as file:
        robot_description = file.read()

    robot_state_publisher = Node(
        package = 'robot_state_publisher',
        executable = 'robot_state_publisher',
        parameters=[
            {'robot_description' : robot_description}
        ],
        output='screen'
    )

    joint_state_publisher_gui = Node(
        package = 'joint_state_publisher_gui',
        executable = 'joint_state_publisher_gui',
        output = 'screen',
    )

    rviz_config_path = os.path.join(
        package_path,
        'rviz',
        'display.rviz'
    )

    rviz = Node(
        package = 'rviz2',
        executable = 'rviz2',
        arguments = ['-d', rviz_config_path],
        output = 'screen'
    )

    return LaunchDescription([
        robot_state_publisher,
        joint_state_publisher_gui,
        rviz
    ])
