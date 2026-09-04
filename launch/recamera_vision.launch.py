from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    recamera_ip = LaunchConfiguration("recamera_ip")
    recamera_ip_parameter = ParameterValue(recamera_ip, value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument(
            "recamera_ip",
            default_value="",
            description="IP address of the reCamera device",
        ),
        Node(
            package="recamera_vision",
            executable="recamera_vision_node",
            name="recamera_vision_node",
            output="screen",
            parameters=[{"recamera_ip": recamera_ip_parameter}],
        ),
    ])
