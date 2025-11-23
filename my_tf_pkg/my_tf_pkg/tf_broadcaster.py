import rclpy
from rclpy.node import Node

# 1. 导入 TF2 广播者 和 消息类型
# (这会成功，因为你的 venv 继承了系统包)
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped

# 2. 导入一个库来处理“旋转” (四元数)
# (这也会成功，因为你的 venv 继承了系统包)
import tf_transformations
import math

class StaticTfBroadcaster(Node):
    def __init__(self):
        super().__init__('my_static_tf_broadcaster')
        
        # 3. (核心) 创建一个 TF 广播者 (Broadcaster)
        self.tf_broadcaster = TransformBroadcaster(self)

        # 4. (核心) 创建一个“闹钟” (Timer)
        #    我们将以 10Hz (0.1秒) 的频率周期性地“广播”这个变换
        self.timer = self.create_timer(0.1, self.broadcast_timer_callback)
        
        self.get_logger().info('TF 广播者已启动，正在发布 base_link -> lidar_frame...')

    def broadcast_timer_callback(self):
        # 这是“闹钟”响起时要执行的函数
        
        # 5. (核心) 创建一个“变换消息” (TransformStamped)
        t = TransformStamped()

        # --- 填写“包裹”的头部 ---
        t.header.stamp = self.get_clock().now().to_msg() # (A) 时间戳：设为“现在”
        t.header.frame_id = 'base_link'                   # (B) 父坐标系：“相对于谁？” -> 相对于“底盘”
        t.child_frame_id = 'lidar_frame'                  # (C) 子坐标系：“我是谁？” -> 我是“激光雷达”

        # --- 填写“包裹”的内容 (变换) ---
        
        # (D) 移动 (Translation) - 我们假设雷达安装在底盘中心“前方 0.1 米”处
        t.transform.translation.x = 0.1
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.0

        # (E) 旋转 (Rotation) - (使用四元数)
        # 假设雷达是正着安装的，没有旋转
        q = tf_transformations.quaternion_from_euler(0, 0, 0) # (roll, pitch, yaw)
        
        t.transform.rotation.x = q[0]
        t.transform.rotation.y = q[1]
        t.transform.rotation.z = q[2]
        t.transform.rotation.w = q[3]

        # 6. (核心) 发送广播！
        self.tf_broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    node = StaticTfBroadcaster()
    try:
        # 7. (核心) rclpy.spin() 会驱动“闹钟” (Timer)
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass # (允许 Ctrl+C 来停止)
    
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()