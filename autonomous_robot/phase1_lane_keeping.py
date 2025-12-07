#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np

class LaneFollower(Node):
    def __init__(self):
        super().__init__('lane_follower_node')
        self.subscription = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.bridge = CvBridge()
        self.stop_flag = False  # متغير عشان نتأكد إننا وقفنا خلاص
        self.get_logger().info('Phase 1: Lane Keeping + Stop Node Started! 🏁')

    def image_callback(self, msg):
        # لو الروبوت وصل للنهاية ووقف، مش محتاجين نعالج صور تاني
        if self.stop_flag:
            stop_msg = Twist()
            stop_msg.linear.x = 0.0
            stop_msg.angular.z = 0.0
            self.publisher_.publish(stop_msg)
            return

        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        except Exception as e:
            self.get_logger().error(f'Error: {e}')
            return

        height, width, _ = cv_image.shape
        desire_roi = cv_image[int(height/2):height, :] # النص اللي تحت بس

        # ================= 1. الكشف عن خط النهاية (الأخضر) =================
        # اللون الأخضر في BGR هو (0, 255, 0) تقريباً
        # بنحط مدى (Range) عشان نلقطه حتى لو الإضاءة مغيرة درجته شوية
        lower_green = np.array([0, 150, 0])
        upper_green = np.array([50, 255, 50])
        
        green_mask = cv2.inRange(desire_roi, lower_green, upper_green)
        
        # بنعد عدد النقط الخضراء في الصورة
        green_pixel_count = cv2.countNonZero(green_mask)
        
        # لو شفت أكتر من 500 نقطة خضراء، يبقى أنا عند الخط!
        self.get_logger().info(f'Green Pixels: {green_pixel_count}')
        if green_pixel_count > 20000:
            self.get_logger().info('Green Line Detected! Stopping... 🛑')
            
            # أمر التوقف
            stop_msg = Twist()
            stop_msg.linear.x = 0.0
            stop_msg.angular.z = 0.0
            self.publisher_.publish(stop_msg)
            
            self.stop_flag = True # ارفع العلم عشان نوقف الشغل
            return

        # ================= 2. الحفاظ على المسار (الأبيض) =================
        lower_white = np.array([200, 200, 200])
        upper_white = np.array([255, 255, 255])
        white_mask = cv2.inRange(desire_roi, lower_white, upper_white)

        M = cv2.moments(white_mask)
        twist = Twist()

        if M['m00'] > 0:
            cx = int(M['m10'] / M['m00'])
            cy = int(M['m01'] / M['m00'])
            
            # رسم نقطة حمراء للمتابعة
            cv2.circle(cv_image, (cx, cy + int(height/2)), 10, (0, 0, 255), -1)

            # معادلة التحكم (P-Controller)
            err = cx - width/2
            twist.linear.x = 0.2
            twist.angular.z = -float(err) / 100.0
        else:
            # لو مش شايف خطوط، امشي ببطء للأمام (أمان)
            twist.linear.x = 0.8
            twist.angular.z = 0.0

        self.publisher_.publish(twist)

        # عرض النوافذ (للمتابعة بعينك)
        cv2.imshow("Camera View", cv_image)
        cv2.imshow("Green Detection", green_mask) # دي عشان تشوف هو لاقط الأخضر ولا لأ
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = LaneFollower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()