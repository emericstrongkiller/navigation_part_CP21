import os
from glob import glob
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    # Get config directory and find the yaml file
    map_server_config_dir = os.path.join(get_package_share_directory('map_server'), 'config')
    yaml_files = glob(os.path.join(map_server_config_dir, '*.yaml'))
    
    if not yaml_files:
        raise RuntimeError("No YAML map file found in config directory")
    
    map_file = yaml_files[0]  # Use the first yaml file found

    # AMCL config file (sim only)
    localization_server_config_dir = get_package_share_directory('localization_server')
    amcl_config_file = os.path.join(localization_server_config_dir, 'config', 'amcl_config_sim.yaml')

    return LaunchDescription([
        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[
                {'use_sim_time': True},
                {'yaml_filename': map_file}
            ],
        ),
        
        Node(
            package='nav2_amcl',
            executable='amcl',
            name='amcl',
            output='screen',
            parameters=[
                amcl_config_file,
                {'use_sim_time': True},
                {'yaml_filename': map_file}
            ],
            remappings=[
                ('scan', '/fastbot_1/scan'),
                ('odom', '/fastbot_1/odom')
            ]
        ),

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_localization',
            output='screen',
            parameters=[
                {'use_sim_time': True},
                {'autostart': True},
                {'node_names': ['map_server', 'amcl']}
            ]
        )
    ])