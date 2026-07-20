#!/usr/bin/env python3
#
# Copyright 2026 XYZ Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# Author: Sujin An


import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    package_name = 'deux_description'
    pkg = get_package_share_directory(package_name)
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(pkg, '..') + ':' + os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )

    robot_arg = DeclareLaunchArgument(
        name='robot', default_value='deux',
        description='Robot to spawn: deux | deux_body | left_hand | right_hand'
    )
    world_arg = DeclareLaunchArgument(
        name='world', default_value='empty.sdf',
        description='World to load: a bundled gz sim world name (e.g. empty.sdf) '
                    'or an absolute path to a world file in this package'
    )
    robot = LaunchConfiguration('robot')
    world = LaunchConfiguration('world')

    # (xacro path,) per robot option
    robot_configs = {
        'deux':         ('deux/deux.urdf.xacro',),
        'deux_body':    ('common/deux_body/deux_body.urdf.xacro',),
        'left_hand':    ('common/left_hand/deux_left_hand.urdf.xacro',),
        'right_hand':   ('common/right_hand/deux_right_hand.urdf.xacro',),
    }

    robot_descriptions = {}
    for name, (urdf_path,) in robot_configs.items():
        xacro_file = os.path.join(pkg, 'urdf', urdf_path)
        robot_descriptions[name] = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    robot_conditions = {
        name: IfCondition(PythonExpression(["'", robot, "' == '", name, "'"])) for name in robot_configs.keys()
    }

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': [world, ' -r']}.items()
    )

    clock_bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        parameters=[{'use_sim_time': True}], output='screen'
    )

    return LaunchDescription([
        gz_resource_path,
        robot_arg,
        world_arg,
        gz_sim,
        clock_bridge,

        *[Node(package='robot_state_publisher', executable='robot_state_publisher',
                parameters=[{'robot_description': robot_descriptions[name], 'use_sim_time': True}],
                condition=robot_conditions[name], output='screen')
        for name in robot_configs.keys()],

        # One spawn (gz sim create) node per robot option, each pulling its
        # own robot_description from the matching robot_state_publisher above
        *[Node(package='ros_gz_sim', executable='create',
                arguments=['-topic', 'robot_description', '-name', name, '-z', '0.05'],
                condition=robot_conditions[name], output='screen')
        for name in robot_configs.keys()],
    ])