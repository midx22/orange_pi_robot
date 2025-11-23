import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    # 1. (新) 找到你的 'my_param_pkg' 包的“安装路径”
    pkg_share_dir = get_package_share_directory('my_param_pkg')

    # 2. (新) 确定你的“配置文件”的“完整路径”
    config_file_path = os.path.join(pkg_share_dir, 'config', 'my_params.yaml')

    # 3. (核心) 定义你要启动的节点
    param_talker_node = Node(
        package='my_param_pkg',
        executable='my_param_node', # (我们将在 setup.py 中注册它)

        # 4. (魔法！) “喂”给这个节点
        #    告诉它：“启动时，请从这个文件加载你的参数！”
        parameters=[config_file_path]
    )

    # 5. 返回“总清单”
    return LaunchDescription([
        param_talker_node
    ])