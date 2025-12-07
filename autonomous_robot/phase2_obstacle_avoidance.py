#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from rclpy.qos import QoSProfile, ReliabilityPolicy
import math
import numpy as np

class Phase2FinalLogic(Node):
    def __init__(self):
        super().__init__('phase2_final_logic')
        
        qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)
        self.sub_odom = self.create_subscription(Odometry, '/odom', self.odom_callback, qos)
        self.sub_scan = self.create_subscription(LaserScan, '/scan', self.scan_callback, qos)
        self.pub_cmd = self.create_publisher(Twist, '/cmd_vel', 10)
        self.timer = self.create_timer(0.05, self.control_loop)

        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.front_dist = 10.0
        self.odom_received = False
        
        self.target_y = -0.2 
        # قيمة ابتدائية بعيدة لضمان عمل الحساسات في البداية
        self.last_switch_x = -10.0 
        
        self.get_logger().info('Phase 2: Left=1.5m (Std), Right=1.0m (Sharp) Started! ⚡')

    def odom_callback(self, msg):
        self.odom_received = True
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.z + q.w * q.x)
        self.yaw = math.atan2(siny_cosp, cosy_cosp)

    def scan_callback(self, msg):
        ranges = np.array(msg.ranges)
        angles = np.arange(len(ranges)) * msg.angle_increment + msg.angle_min
        
        valid = (ranges > 0.1) & (ranges < 3.0) & (np.isfinite(ranges))
        r_valid = ranges[valid]
        a_valid = angles[valid]
        
        px = r_valid * np.cos(a_valid)
        py = r_valid * np.sin(a_valid)
        
        # الفلتر: نرى العقبات أمامنا في الحارة
        obstacles = px[(px > 0.1) & (px < 2.5) & (np.abs(py) < 0.18)]
        
        if len(obstacles) > 0:
            self.front_dist = np.min(obstacles)
        else:
            self.front_dist = 10.0

    def control_loop(self):
        if not self.odom_received: return

        twist = Twist()

        # قفل الأمان (3 أمتار)
        safe_to_scan = (self.x - self.last_switch_x) > 3.0

        if safe_to_scan:
            # === العقبة الأولى (الناجحة) ===
            # الروبوت في اليمين، يريد الذهاب لليسار
            if self.target_y == -0.2:
                # أبقيناها 1.5 متر كما كانت في المحاولة الناجحة
                if self.front_dist < 1.5: 
                    self.get_logger().info('Obstacle 1 (Left): Standard Turn ⬅️')
                    self.target_y = 0.2
                    self.last_switch_x = self.x
            
            # === العقبة الثانية (التي تحتاج إصلاح) ===
            # الروبوت في اليسار، يريد الذهاب لليمين
            elif self.target_y == 0.2:
                # قللنا المسافة لـ 1.0 متر لإجباره على الاقتراب أكثر
                # هذا يمنع الانحراف المبكر ويجعل الالتفاف حاداً بعيداً عن الصندوق
                if self.front_dist < 1:
                    self.get_logger().info('Obstacle 2 (Right): Late/Sharp Turn ➡️')
                    self.target_y = -0.45
                    self.last_switch_x = self.x

        # شرط التوقف
        if self.x >= 10.0:
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            self.pub_cmd.publish(twist)
            self.get_logger().info('Finished! 🏁', once=True)
            return

        # المتحكم (P-Controller)
        error_y = self.target_y - self.y
        
        twist.linear.x = 0.33
        
        # معادلة الدوران
        twist.angular.z = (1.85 * error_y) - (1.3 * self.yaw)
        twist.angular.z = max(min(twist.angular.z, 1.5), -1.5)

        self.pub_cmd.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = Phase2FinalLogic()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()