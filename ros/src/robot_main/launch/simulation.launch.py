import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node


def generate_launch_description():

    # este script executa o nó do robô, inicia o gazebo,
    # insere o robô no gazebo e inicia o nó de controle
    # remoto (teleop). Altere as variáveis abaixo caso
    # faça alterações na estrutura do projeto

    launch_folder = 'launch'
    robot_name = 'robot_main'
    robot_launch_script = 'robot.launch.py'

    worlds_folder = 'worlds'
    world_file = 'obstacles.world'
    gazebo_launch_script = 'gazebo.launch.py'
    

    world_location = os.path.join(
        get_package_share_directory(robot_name),
        worlds_folder,
        world_file
    )


    robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory(robot_name),
                launch_folder,
                robot_launch_script
            )
        ]), 
        launch_arguments = {
            'use_sim_time': 'true'
        }.items()
    )

    
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                launch_folder,
                gazebo_launch_script
            )
        ]),
        launch_arguments = {
            'world': world_location
        }.items()
    )

    
    spawn = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description','-entity', 'my_bot'],
        output='screen'
    )


    teleop = Node(
        package='teleop_twist_keyboard',
        executable="teleop_twist_keyboard",
        name='teleop',
        output='screen',
        prefix = 'xterm -e'
    )


    return LaunchDescription([
        robot,
        gazebo,
        spawn,
        teleop
    ])