import rclpy
from rclpy.node import Node
from rclpy.time import Time # (新) 导入时间戳

# 1. (新) 导入 TF2 监听者 和 缓冲区
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener

# 2. (新) 导入 TF2 可能会抛出的所有“异常”
from tf2_ros import LookupException, ConnectivityException, ExtrapolationException

import math

class MyTfListener(Node):
    def __init__(self):
        super().__init__('my_tf_listener')

        # 3. (核心) 创建一个 TF "缓冲区" (Buffer)
        #    它就像是“侦探”的大脑，用来存储所有收听到的“坐标关系”
        self.tf_buffer = Buffer()

        # 4. (核心) 创建一个 TF "监听者" (TransformListener)
        #    它就像是“侦探”的耳朵。
        #    它会自动在后台“订阅” /tf 话题...
        #    ...并自动把收到的所有“关系”信息 喂给 “大脑”(self.tf_buffer)
        self.tf_listener = TransformListener(self.tf_buffer, self)

        # 5. (核心) 创建一个“闹钟” (Timer)
        #    我们将每 1.0 秒“查询”一次 TF 树
        self.timer = self.create_timer(1.0, self.timer_callback)

        self.get_logger().info('TF 监听者已启动，准备查询坐标变换...')

    def timer_callback(self):
        # 这是“闹钟”响起时要执行的函数

        # 6. (核心) 准备我们的“问题”
        from_frame = 'lidar_frame'  # (子) “从”这个坐标系
        to_frame = 'base_link'      # (父) “变换到”这个坐标系

        # 7. (核心) 向“大脑”(tf_buffer)“提问”
        try:
            # (关键一行) "嘿，大脑！请立刻告诉我 'lidar_frame' 和 'base_link' 之间的变换！"
            # (Time() 表示“我想要最新的可用变换”)
            t = self.tf_buffer.lookup_transform(
                to_frame,
                from_frame,
                Time()) # 获取最新的变换

            # 8. (成功) 如果“提问”成功，打印结果
            self.get_logger().info(
                f"成功查到变换: '{from_frame}' 相对于 '{to_frame}'\n"
                f"  - 移动 (Translation): [x: {t.transform.translation.x:.3f}, "
                f"y: {t.transform.translation.y:.3f}, z: {t.transform.translation.z:.3f}]\n"
                f"  - 旋转 (Rotation): [x: {t.transform.rotation.x:.3f}, "
                f"y: {t.transform.rotation.y:.3f}, z: {t.transform.rotation.z:.3f}, "
                f"w: {t.transform.rotation.w:.3f}]"
            )

        except (LookupException, ConnectivityException, ExtrapolationException) as e:
            # 9. (失败) 如果“提问”失败，打印错误
            # (这在刚启动时是“正常”的，因为“广播者”可能还没启动)
            self.get_logger().warn(f"无法查询变换: {e}")


def main(args=None):
    rclpy.init(args=args)
    node = MyTfListener()
    try:
        # 10. rclpy.spin() 会驱动“闹钟” (Timer) 和“监听者” (Listener)
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()