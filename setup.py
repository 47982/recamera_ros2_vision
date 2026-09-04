import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'recamera_vision'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='li',
    maintainer_email='185500110+47982@users.noreply.github.com',
    description=(
        'ROS 2 integration for reCamera on-device YOLO inference using '
        'standard vision messages.'
    ),
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'recamera_vision_node = '
            'recamera_vision.recamera_vision_node:main',
            'recamera_detection_viewer = '
            'recamera_vision.recamera_detection_viewer:main',
            'recamera_detection_monitor = '
            'recamera_vision.recamera_detection_monitor:main',
        ],
    },
)
