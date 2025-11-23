#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped, Quaternion, Twist
from tf2_ros import TransformBroadcaster
import serial
import math
import threading

class STM32Bridge(Node):
    def __init__(self):
        super().__init__('stm32_bridge_node')

        # --- 1. 参数配置 ---
        # 默认端口 ACM0，波特率 115200
        self.declare_parameter('port', '/dev/ttyACM0') 
        self.declare_parameter('baudrate', 115200)
        self.declare_parameter('odom_frame', 'odom')
        self.declare_parameter('base_frame', 'base_link')

        port = self.get_parameter('port').value
        baud = self.get_parameter('baudrate').value
        self.odom_frame = self.get_parameter('odom_frame').value
        self.base_frame = self.get_parameter('base_frame').value

        # --- 2. 连接串口 ---
        try:
            self.ser = serial.Serial(port, baud, timeout=1)
            self.get_logger().info(f'✅ Connected to STM32 on {port} at {baud}')
        except Exception as e:
            self.get_logger().fatal(f'❌ Failed to connect to serial port: {e}')
            exit(1)

        # --- 3. 初始化 ROS 通信 ---
        # 发布者：发布里程计数据
        self.odom_pub = self.create_publisher(Odometry, 'odom', 50)
        self.tf_broadcaster = TransformBroadcaster(self)

        # 订阅者：监听速度指令 (cmd_vel) -> 发送给 STM32
        self.create_subscription(Twist, 'cmd_vel', self.cmd_vel_callback, 10)

        # --- 4. 启动接收线程 ---
        # 专门开一个线程去“听”STM32发上来的数据
        self.read_thread = threading.Thread(target=self.read_serial_data)
        self.read_thread.daemon = True
        self.read_thread.start()

    # ---------------------------------------------------------
    # 任务 A: 接收 ROS 指令 -> 发送给 STM32 (对应你的 C 代码)
    # ---------------------------------------------------------
    def cmd_vel_callback(self, msg):
        vx = msg.linear.x      # 前进速度 (m/s)
        vth = msg.angular.z    # 转向速度 (rad/s)

        # 拼接字符串: "CMD,线速度,角速度\n"
        # 保留3位小数，例如: CMD,0.200,-0.500
        # 注意：末尾加 \n 是为了让下位机知道指令结束（虽然你的C代码用的buffer处理，加个换行符更稳妥）
        command = f"CMD,{vx:.3f},{vth:.3f}\n"

        try:
            self.ser.write(command.encode('utf-8'))
            # 调试时可以打开下面这行注释，看发了什么
            # self.get_logger().info(f'Sent: {command.strip()}')
        except Exception as e:
            self.get_logger().error(f"Serial write failed: {e}")

    # ---------------------------------------------------------
    # 任务 B: 读取 STM32 数据 -> 发布 Odom/TF
    # ---------------------------------------------------------
    def read_serial_data(self):
        while rclpy.ok():
            try:
                if self.ser.in_waiting:
                    # 读取一行数据 (假设下位机发送也带 \n)
                    line = self.ser.readline().decode('utf-8', errors='ignore').strip()
                    if not line:
                        continue
                    
                    # 解析CSV格式: x,y,theta,vx,vth
                    parts = line.split(',')
                    if len(parts) == 5:
                        try:
                            pos_x = float(parts[0])
                            pos_y = float(parts[1])
                            theta = float(parts[2])
                            vx = float(parts[3])
                            vth = float(parts[4])

                            self.publish_odom(pos_x, pos_y, theta, vx, vth)
                        except ValueError:
                            pass
            except Exception as e:
                self.get_logger().error(f'Serial read error: {e}')

    def publish_odom(self, x, y, theta, vx, vth):
        current_time = self.get_clock().now().to_msg()
        
        # 欧拉角 -> 四元数
        q = Quaternion()
        q.z = math.sin(theta / 2.0)
        q.w = math.cos(theta / 2.0)

        # 1. 发布 /odom 话题
        odom = Odometry()
        odom.header.stamp = current_time
        odom.header.frame_id = self.odom_frame
        odom.child_frame_id = self.base_frame

        odom.pose.pose.position.x = x
        odom.pose.pose.position.y = y
        odom.pose.pose.orientation = q

        odom.twist.twist.linear.x = vx
        odom.twist.twist.angular.z = vth

        # 填充协方差 (防止 Nav2 报错)
        odom.pose.covariance = [0.01 if i in [0, 7, 35] else 0.0 for i in range(36)]
        odom.twist.covariance = [0.02 if i in [0, 7, 35] else 0.0 for i in range(36)]

        self.odom_pub.publish(odom)

        # 2. 发布 TF 变换 (odom -> base_link)
        t = TransformStamped()
        t.header.stamp = current_time
        t.header.frame_id = self.odom_frame
        t.child_frame_id = self.base_frame

        t.transform.translation.x = x
        t.transform.translation.y = y
        t.transform.translation.z = 0.0
        t.transform.rotation = q

        self.tf_broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    node = STM32Bridge()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()