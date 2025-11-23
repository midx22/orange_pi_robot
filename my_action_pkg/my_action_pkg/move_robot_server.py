import rclpy
from rclpy.node import Node
import time # (新) 我们需要 "time" 库来模拟一个耗时的任务

# (新) 导入 "ActionServer" 和 "GoalStatus"
from rclpy.action import ActionServer

# (新) 导入我们自己定义的 "MoveRobot" 动作接口
from action_msgs.msg import GoalStatus

class MoveRobotServer(Node):
    def __init__(self):
        super().__init__('move_robot_server')

        # (核心) 创建一个“动作服务端” (Action Server)
        self._action_server = ActionServer(
            self,
            MoveRobot,                  # 1. 动作类型 (我们的 .action 接口)
            'move_robot',               # 2. 动作名称 (Client 将通过这个名字呼叫)
            self.execute_callback)      # 3. (关键绑定) 收到“目标”时要调用的函数

        self.get_logger().info('“移动机器人”动作服务端已启动，等待“目标”...')

    def execute_callback(self, goal_handle):
        """
        这是“司机”的核心工作逻辑。
        当一个新“目标”(Goal) 被接收并“接受”(accept)时，这个函数会被调用。
        'goal_handle' 是这个任务的“句柄”，你可以用它来汇报进度。
        """

        # 1. 打印收到的“目标”
        target_distance = goal_handle.request.distance
        self.get_logger().info(f'收到新目标：移动 {target_distance:.2f} 米...')

        # 2. (新) 创建一个“反馈”(Feedback)消息包
        feedback_msg = MoveRobot.Feedback()
        feedback_msg.distance_traveled = 0.0

        # 3. (新) 创建一个“结果”(Result)消息包
        result_msg = MoveRobot.Result()

        # 4. (模拟) 这是你的“长周期任务”
        # 我们假设每 1 秒移动 0.1 米
        total_steps = int(target_distance / 0.1)

        for i in range(1, total_steps + 1):

            # (新) 检查“乘客”(Client) 是否中途“取消”了任务
            if goal_handle.is_cancel_requested:
                goal_handle.canceled() # (A) 标记任务为“已取消”
                self.get_logger().info('任务已被“乘客”取消！')
                result_msg.success = False
                result_msg.total_distance_traveled = feedback_msg.distance_traveled
                return result_msg # (B) 立刻退出并返回“结果”

            # (模拟工作)
            time.sleep(1.0) # 模拟移动 0.1 米花了 1 秒钟

            # 5. (新) 更新并“发布”反馈 (Feedback)
            feedback_msg.distance_traveled = i * 0.1
            self.get_logger().info(f'反馈：已移动 {feedback_msg.distance_traveled:.2f} 米...')
            goal_handle.publish_feedback(feedback_msg)

        # 6. (新) 任务成功完成
        goal_handle.succeed()

        # 7. 填写最终“结果”
        result_msg.success = True
        result_msg.total_distance_traveled = feedback_msg.distance_traveled
        self.get_logger().info('任务成功完成！')

        return result_msg


def main(args=None):
    rclpy.init(args=args)
    node = MoveRobotServer()

    # 8. (关键) rclpy.spin() 会让“司机”保持在岗，等待新“目标”
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()