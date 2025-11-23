import rclpy
from rclpy.node import Node

# (新) 导入 "ActionClient"
from rclpy.action import ActionClient

# (新) 导入我们自己定义的 "MoveRobot" 动作接口
from my_interfaces_pkg.action import MoveRobot

# (新) 导入 GoalStatus 来检查最终状态
from action_msgs.msg import GoalStatus

class MoveRobotClient(Node):
    def __init__(self):
        super().__init__('move_robot_client')

        # (核心) 创建一个“动作客户端” (Action Client)
        self._action_client = ActionClient(
            self,
            MoveRobot,          # 1. 动作类型 (我们的 .action 接口)
            'move_robot')       # 2. 动作名称 (必须与 Server 端完全一致)

        self.get_logger().info('“移动机器人”客户端已启动...')

    def send_goal(self, distance):
        """
        这是“乘客”的“叫车”函数
        """
        self.get_logger().info('等待“司机”(Action Server)上线...')
        # 3. (关键) 必须等待“司机”上线
        self._action_client.wait_for_server()

        # 4. 创建一个“目标”(Goal) 包裹
        goal_msg = MoveRobot.Goal()
        goal_msg.distance = float(distance) # (确保是浮点数)

        self.get_logger().info(f'发送“目标”：移动 {distance} 米。')

        # 5. (核心) 异步发送“目标”
        #    这会“叫车”，但“不会”卡住
        #    我们还“绑定”了两个回调函数：
        self._send_goal_future = self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback) # <--- (绑定) 收到“中途反馈”时，调用这个函数

        # 6. (关键) 为“发送目标”这个动作本身，再绑定一个回调
        #    这个回调是用来检查“司机”是否“接受”了你的订单
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        """
        (回调 1) 当“司机”回复“我接不接单”时，此函数被调用
        """
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('“司机”拒绝了订单！')
            return

        self.get_logger().info('“司机”接受了订单，车辆开始移动...')

        # 7. (关键) 既然“司机”接单了，我们现在就“挂”在电话上，等待“最终结果”
        #    我们为“获取结果”这个动作，再绑定“最终回调”
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        """
        (回调 2) 当“司机”说“任务已完成/失败/取消”时，此函数被调用
        """
        result = future.result().result
        status = future.result().status

        if status == GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().info('--- 任务成功！ ---')
            self.get_logger().info(f'最终结果: 成功? {result.success}, 总共移动了: {result.total_distance_traveled:.2f} 米')
        else:
            self.get_logger().error(f'--- 任务失败！ --- (状态码: {status})')

        # (任务结束，安全退出)
        rclpy.shutdown()

    def feedback_callback(self, feedback_msg):
        """
        (回调 3) 当“司机”在“中途汇报”时，此函数被调用
        """
        # feedback_msg 是一个 MoveRobot.Feedback 对象
        distance_traveled = feedback_msg.feedback.distance_traveled
        self.get_logger().info(f'收到中途反馈: 已移动 {distance_traveled:.2f} 米...')


def main(args=None):
    rclpy.init(args=args)

    # (我们不再从命令行获取，直接在代码里写死目标)
    # (你也可以修改这里，让它从 sys.argv 读取)
    TARGET_DISTANCE = 0.5 # (米)

    node = MoveRobotClient()

    # 8. (关键) “乘客”开始“叫车”
    node.send_goal(TARGET_DISTANCE)

    # 9. (关键) rclpy.spin()
    #    客户端也必须 spin()！
    #    spin() 会让节点“活”着，这样它才能“接收”反馈和结果
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    # (当 rclpy.shutdown() 被调用时, spin 会退出)

if __name__ == '__main__':
    main()