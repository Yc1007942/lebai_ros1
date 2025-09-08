#!/usr/bin/env python3
"""
Test script for the LeBai gripper ROS 1 node.

Usage:
    # Terminal 1: Start the gripper node
    roslaunch lebai_gripper_ros1 lebai_gripper.launch port:=/dev/ttyUSB0
    
    # Terminal 2: Run this test
    python3 test_ros1_gripper.py
"""

import rospy
from std_msgs.msg import UInt8, Bool
from std_srvs.srv import Trigger, TriggerRequest
import time

class LebaiGripperTester:
    def __init__(self):
        rospy.init_node('lebai_gripper_tester')
        self.pos_pub = rospy.Publisher('/lebai_gripper/cmd/position', UInt8, queue_size=10)
        self.force_pub = rospy.Publisher('/lebai_gripper/cmd/force', UInt8, queue_size=10)
        self.speed_pub = rospy.Publisher('/lebai_gripper/cmd/speed', UInt8, queue_size=10)
        self.current_pos = 0
        self.current_torque = 0
        self.is_done = False
        self.is_homed = False
        self.pos_sub = rospy.Subscriber('/lebai_gripper/state/position', UInt8, self.pos_callback)
        self.torque_sub = rospy.Subscriber('/lebai_gripper/state/torque', UInt8, self.torque_callback)
        self.done_sub = rospy.Subscriber('/lebai_gripper/state/done', Bool, self.done_callback)
        self.homed_sub = rospy.Subscriber('/lebai_gripper/state/homed', Bool, self.homed_callback)
        self.home_client = rospy.ServiceProxy('/lebai_gripper/home', Trigger)
        rospy.sleep(2.0)
        rospy.loginfo("LeBai Gripper Tester initialized")
        
    def pos_callback(self, msg):
        self.current_pos = msg.data
        
    def torque_callback(self, msg):
        self.current_torque = msg.data
        
    def done_callback(self, msg):
        self.is_done = msg.data
        
    def homed_callback(self, msg):
        self.is_homed = msg.data
        
    def publish_position(self, pos):
        msg = UInt8()
        msg.data = pos
        self.pos_pub.publish(msg)
        
    def publish_force(self, force):
        msg = UInt8()
        msg.data = force
        self.force_pub.publish(msg)
        
    def publish_speed(self, speed):
        msg = UInt8()
        msg.data = speed
        self.speed_pub.publish(msg)
        
    def wait_for_completion(self, timeout=10.0):
        start_time = rospy.Time.now()
        while not self.is_done and (rospy.Time.now() - start_time).to_sec() < timeout:
            rospy.sleep(0.1)
        return self.is_done
        
    def run_test(self):
        rospy.loginfo("LeBai Gripper ROS 1 Test")
        rospy.loginfo(f"Initial state: Pos={self.current_pos}%, Torque={self.current_torque}%, Homed={self.is_homed}")
        rospy.loginfo("Setting force to 50% and speed to 30%")
        self.publish_force(50)
        self.publish_speed(30)
        rospy.sleep(0.5)
        rospy.loginfo(" Test 1: Opening gripper to 100%...")
        self.publish_position(100)
        if self.wait_for_completion():
            rospy.loginfo(f" Opened to: Pos={self.current_pos}%, Torque={self.current_torque}%")
        else:
            rospy.logwarn(" Opening timed out")
        
        rospy.sleep(2.0)
        rospy.loginfo(" Test 2: Closing gripper to 0% - monitoring torque...")
        self.publish_position(0)
        for i in range(30):
            rospy.sleep(0.3)
            status = ''
            if self.current_torque > 50:
                status = ' HIGH FORCE!'
            elif self.current_torque > 20:
                status = ' Force detected'
            elif self.current_torque > 5:
                status = ' Light contact'
            
            rospy.loginfo(f"Pos: {self.current_pos:3d}%, Torque: {self.current_torque:3d}%, Done: {self.is_done} {status}")
            
            if self.is_done:
                rospy.loginfo(' Movement completed!')
                break
                
        # Test 3: Home gripper (if service is available)
        try:
            rospy.loginfo(" Test 3: Attempting to home gripper...")
            response = self.home_client()
            if response.success:
                rospy.loginfo(f" Homing: {response.message}")
            else:
                rospy.logwarn(f" Homing failed: {response.message}")
        except rospy.ServiceException as e:
            rospy.logwarn(f" Home service call failed: {e}")
            
        rospy.sleep(2.0)
        
        # Final state
        rospy.loginfo(f"Final state: Pos={self.current_pos}%, Torque={self.current_torque}%, Homed={self.is_homed}")
        rospy.loginfo("Test Complete")


if __name__ == "__main__":
    try:
        tester = LebaiGripperTester()
        tester.run_test()
    except rospy.ROSInterruptException:
        pass
    except Exception as e:
        rospy.logerr(f"Test failed: {e}")
