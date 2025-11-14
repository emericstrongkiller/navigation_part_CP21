from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import PathJoinSubstitution

def generate_launch_description():

    config_dir = get_package_share_directory('path_planner_server')

    # Determine config file names based on the condition, using PythonExpression for the filename part
    controller_config_name = 'controller_sim.yaml'
    bt_navigator_config_name = 'bt_navigator_sim.yaml'
    planner_config_name = 'planner_sim.yaml'
    recovery_config_name = 'recoveries_sim.yaml'

    # Construct full paths using PathJoinSubstitution
    controller_yaml = PathJoinSubstitution([config_dir, 'config', controller_config_name])
    bt_navigator_yaml = PathJoinSubstitution([config_dir, 'config', bt_navigator_config_name])
    planner_yaml = PathJoinSubstitution([config_dir, 'config', planner_config_name])
    recovery_yaml = PathJoinSubstitution([config_dir, 'config', recovery_config_name])


    return LaunchDescription([

        # Node for controller_server in simulation (with remapping)
        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            output='screen',
            parameters=[controller_yaml, {'use_sim_time': True}],
            remappings=[('cmd_vel', '/fastbot_1/cmd_vel')]
            ),

        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            output='screen',
            parameters=[planner_yaml, {'use_sim_time': True}]
        ),

        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='recoveries_server',
            parameters=[recovery_yaml, {'use_sim_time': True}],
            output='screen'
        ),

        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            output='screen',
            parameters=[bt_navigator_yaml, {'use_sim_time': True}]
        ),

        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            arguments=["-d", "/home/user/ros2_ws/src/path_planner_server/rviz/path_planner.rviz"],
            parameters=[{"use_sim_time": True}],
        ),

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_pathplanner',
            output='screen',
            parameters=[{'use_sim_time': True},
                        {'autostart': True},
                        {'node_names': ['planner_server',
                                        'controller_server', # Note: We use 'controller_server' name for lifecycle management, even though there are two conditional Node actions using this name. The lifecycle manager will target the one that is actually launched.
                                        'recoveries_server',
                                        'bt_navigator']}]
        )
    ])