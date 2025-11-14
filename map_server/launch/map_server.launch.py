import os
from glob import glob
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    
    # Get config directory and find the yaml file
    config_dir = os.path.join(get_package_share_directory('map_server'), 'config')
    yaml_files = glob(os.path.join(config_dir, '*.yaml'))
    
    if not yaml_files:
        raise RuntimeError("No YAML map file found in config directory")
    
    map_file = yaml_files[0]

    return LaunchDescription([
        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[{'use_sim_time': True},
                        {'yaml_filename': map_file},
                        {'topic_name': 'map'},
                        {'frame_id': 'map'},
                        {'publish_period_sec': 1.0}]),
                        
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='map_to_odom',
            arguments=['0', '0', '0', '0', '0', '0', 'map', 'fastbot_1_odom']),
                    
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', '/home/user/ros2_ws/src/map_server/rviz/map_display.rviz'],
            parameters=[{'use_sim_time': True}]),
                    
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_mapper',
            output='screen',
            parameters=[{'autostart': True},
                        {'node_names': ['map_server']}])
    ])