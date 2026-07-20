from setuptools import setup
import os
from glob import glob


def package_files(directory):
    paths = []
    for path in glob(os.path.join(directory, '**', '*'), recursive=True):
        if os.path.isfile(path):
            install_dir = os.path.join('share', package_name, os.path.dirname(path))
            paths.append((install_dir, [path]))
    return paths

package_name = 'deux_description'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ]
    + package_files('gazebo')
    + package_files('meshes')
    + package_files('ros2_control')
    + package_files('rviz')
    + package_files('urdf')
    ,
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Sujin An',
    maintainer_email='sujin@xyzcorp.io',
    description='The ' + package_name + ' package',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
        ],
    },
)
