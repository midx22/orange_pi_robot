import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():

    # 1. (关键) 找到你的 'my_robot_description' 包的“安装路径”
    #    'get_package_share_directory' 会帮你找到
    #    .../ros2_ws/install/my_robot_description/share
    pkg_share_dir = get_package_share_directory('my_robot_description')

    # 2. (关键) 确定你的 URDF 文件的“完整路径”
    #    这会生成：.../ros2_ws/install/my_robot_description/share/urdf/my_car.urdf
    urdf_file_path = os.path.join(pkg_share_dir, 'urdf', 'my_car.urdf')

    # 3. (关键) 读取 URDF 文件的“全部内容”
    #    'robot_state_publisher' 需要的是“文件内容”，而不是“文件路径”
    with open(urdf_file_path, 'r') as f:
        robot_description_content = f.read()

    # 4. (核心) 配置并启动 'robot_state_publisher' 节点
    #    这就是“自动 TF 广播者”！
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        # (关键) 把你读取的“URDF 内容”作为“参数”
        # 喂给这个节点
        parameters=[{
            'robot_description': robot_description_content
        }]
    )

    # 5. (可选) 启动 Rviz2
    #    我们顺便把 Rviz2 也加到启动文件里
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
    )

    # 6. 返回“待办事项”列表
    return LaunchDescription([
        robot_state_publisher_node,
        rviz_node
    ])