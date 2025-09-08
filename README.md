chmod +x /home/yc/ros2_ws/src/lebai_gripper_ros1/scripts/lebai_gripper_node

chmod +x /home/yc/ros2_ws/src/lebai_gripper_ros1/scripts/test_ros1_gripper.py

"
# Build (in catkin workspace)
catkin_make

# Launch
roslaunch lebai_gripper_ros1 lebai_gripper.launch port:=/dev/ttyUSB0

# Control
rostopic pub /lebai_gripper/cmd/position std_msgs/UInt8 "data: 50"

# Monitor force
rostopic echo /lebai_gripper/state/torque
"