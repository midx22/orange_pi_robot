from setuptools import setup
import os
from glob import glob

package_name = 'my_param_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],

    # (关键) 告诉 colcon 去安装 launch 和 config 目录
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),

        # (新) 1. “安装” launch 目录
        (os.path.join('share', package_name, 'launch'), 
            glob(os.path.join('launch', '*.launch.py'))),

        # (新) 2. “安装” config 目录
        (os.path.join('share', package_name, 'config'), 
            glob(os.path.join('config', '*.yaml'))),
    ],

    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='HwHiAiUser',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],

    # (关键) 注册你的 Python 节点
    entry_points={
        'console_scripts': [
            'my_param_node = my_param_pkg.my_param_node:main',
        ],
    },
)