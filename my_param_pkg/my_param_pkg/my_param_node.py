import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class ParamTalkerNode(Node):
    def __init__(self):
        super().__init__('my_param_talker')

        # 1. (核心) "声明"一个参数
        #    这告诉 ROS 2：“我（这个节点）“接受”一个名叫 'my_greeting' 的参数。”
        #    "Hello from default!" 是“默认值”，
        #    以防 launch 文件“忘记”提供这个参数。
        self.declare_parameter('my_greeting', 'Hello from default!')

        # 2. (核心) "获取"参数的值
        #    我们从参数服务器“读取”这个值
        greeting_message = self.get_parameter('my_greeting').get_parameter_value().string_value

        self.get_logger().info(f"启动！将要广播的消息是：'{greeting_message}'")

        # 3. 创建一个普通的“广播喇叭” (Talker)
        self.publisher_ = self.create_publisher(String, 'chatter', 10)

        # 4. 创建一个“包裹” (msg)，并把“读取”到的参数值存进去
        self.msg_to_send = String()
        self.msg_to_send.data = greeting_message

        # 5. 创建一个“闹钟” (Timer)，每秒广播一次
        self.timer = self.create_timer(1.0, self.timer_callback)

    def timer_callback(self):
        # “闹钟”响起时，广播那个“已配置好”的包裹
        self.publisher_.publish(self.msg_to_send)
        # 我们只在启动时打印一次，这里就不打印了，防止刷屏

def main(args=None):
    rclpy.init(args=args)
    node = ParamTalkerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()