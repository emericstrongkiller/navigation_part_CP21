#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry

class TimestampFilter(Node):
    def __init__(self):
        super().__init__('timestamp_filter')
        
        # Publishers
        self.scan_pub = self.create_publisher(LaserScan, '/filtered/scan', 10)
        self.odom_pub = self.create_publisher(Odometry, '/filtered/odom', 10)
        
        # Subscribers
        self.scan_sub = self.create_subscription(LaserScan, '/fastbot_1/scan', self.scan_callback, 10)
        self.odom_sub = self.create_subscription(Odometry, '/fastbot_1/odom', self.odom_callback, 10)
        
        # Last timestamps to prevent duplicates
        self.last_scan_time = None
        self.last_odom_time = None
        self.time_increment = 1  # nanoseconds
        
    def scan_callback(self, msg):
        current_time = msg.header.stamp.sec * 1000000000 + msg.header.stamp.nanosec
        
        if self.last_scan_time is not None and current_time <= self.last_scan_time:
            # Fix duplicate/backwards timestamp
            current_time = self.last_scan_time + self.time_increment
            msg.header.stamp.sec = current_time // 1000000000
            msg.header.stamp.nanosec = current_time % 1000000000
            
        self.last_scan_time = current_time
        self.scan_pub.publish(msg)
        
    def odom_callback(self, msg):
        current_time = msg.header.stamp.sec * 1000000000 + msg.header.stamp.nanosec
        
        if self.last_odom_time is not None and current_time <= self.last_odom_time:
            # Fix duplicate/backwards timestamp  
            current_time = self.last_odom_time + self.time_increment
            msg.header.stamp.sec = current_time // 1000000000
            msg.header.stamp.nanosec = current_time % 1000000000
            
        self.last_odom_time = current_time
        self.odom_pub.publish(msg)

def main():
    rclpy.init()
    node = TimestampFilter()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()