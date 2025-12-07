#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# نحن ننشئ "كلاس" يرث صفات الـ Node الأساسية في ROS
class RobotMover(Node):
    def __init__(self):
        # 1. نسمي العقدة "robot_mover_node"
        super().__init__('robot_mover_node')
        
        # 2. ننشئ "ناشر" (Publisher)
        # وظيفته: الصياح بالأوامر في موضوع '/cmd_vel'
        # Twist: نوع الرسالة (سرعة وزاوية)
        # 10: حجم طابور الانتظار (Queue size)
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # 3. ننشئ مؤقت (Timer)
        # وظيفته: تشغيل دالة الحركة كل 0.5 ثانية
        self.timer = self.create_timer(0.5, self.move_robot)
        
        # رسالة ترحيبية تظهر في التيرمينال
        self.get_logger().info('Robot Mover Node Started! 🚀')

    def move_robot(self):
        # هذه الدالة تتكرر كل 0.5 ثانية
        
        msg = Twist() # ننشئ رسالة فارغة
        
        # نحدد السرعة الخطية (للأمام)
        msg.linear.x = 0.5  # متر في الثانية
        
        # نحدد السرعة الدورانية (للدوران)
        msg.angular.z = 0.5 # راديان في الثانية (دوران لليسار)
        
        # إرسال الأمر للروبوت
        self.publisher_.publish(msg)
        self.get_logger().info('Moving... 🚗')

def main(args=None):
    # 1. تهيئة مكتبة ROS
    rclpy.init(args=args)
    
    # 2. إنشاء نسخة من الكلاس الخاص بنا
    node = RobotMover()
    
    # 3. إبقاء البرنامج يعمل (Spinning)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    
    # 4. تنظيف وإغلاق عند الانتهاء
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()