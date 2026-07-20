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
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    package_name = 'deux_description'
    pkg = get_package_share_directory(package_name)

    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=os.path.join(pkg, '..') + ':' + os.environ.get('GZ_SIM_RESOURCE_PATH', '')
    )

    robot_arg = DeclareLaunchArgument(
        name='robot', default_value='deux',
        description='Robot to display: deux | deux_body | left_hand | right_hand'
    )
    robot = LaunchConfiguration('robot')

    # (xacro path, rviz config filename) per robot option
    robot_configs = {
        'deux':         ('deux/deux.urdf.xacro',                       'deux.rviz'),
        'deux_body':    ('common/deux_body/deux_body.urdf.xacro',      'deux_body.rviz'),
        'left_hand':    ('common/left_hand/deux_left_hand.urdf.xacro', 'left_hand.rviz'),
        'right_hand':   ('common/right_hand/deux_right_hand.urdf.xacro','right_hand.rviz'),
    }

    robot_descriptions = {}
    for name, (urdf_path, _) in robot_configs.items():
        xacro_file = os.path.join(pkg, 'urdf', urdf_path)
        robot_descriptions[name] = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    robot_conditions = {
        name: IfCondition(PythonExpression(["'", robot, "' == '", name, "'"])) for name in robot_configs.keys()
    }

    # Resolve each robot's rviz config path, falling back to no -d arg if the file is missing
    rviz_configs = {}
    for name, (_, rviz_filename) in robot_configs.items():
        candidate = os.path.join(pkg, 'rviz', rviz_filename)
        rviz_configs[name] = candidate if os.path.exists(candidate) else None

    return LaunchDescription([
        gz_resource_path,
        robot_arg,

        *[Node(package='robot_state_publisher', executable='robot_state_publisher',
                parameters=[{'robot_description': robot_descriptions[name]}],
                condition=robot_conditions[name], output='screen')
        for name in robot_configs.keys()],

        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui',
            output='screen'),

        # One rviz2 node per robot option, each loading its own matching rviz config
        *[Node(package='rviz2', executable='rviz2',
                arguments=['-d', rviz_configs[name]] if rviz_configs[name] else [],
                condition=robot_conditions[name],
                output='screen')
        for name in robot_configs.keys()],
    ])