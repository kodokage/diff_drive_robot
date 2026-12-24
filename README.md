# Differential Drive Robot — ROS 2 Jazzy

A differential-drive robot simulated in Gazebo Harmonic, with custom Python nodes for forward kinematics, inverse kinematics and wheel odometry.

## 1. Workspace

Environment: Ubuntu 24.04, ROS 2 Jazzy, Gazebo Harmonic.

```text
diff_drive_ws/
└── src/
    ├── diff_drive_description/
    │   ├── urdf/diff_drive_robot.urdf
    │   ├── launch/display.launch.py
    │   ├── launch/simulation.launch.py
    │   ├── config/controllers.yaml
    │   └── rviz/display.rviz
    └── diff_drive_control/
        └── diff_drive_control/
            ├── differential_drive_kinematics.py
            ├── wheel_odometry.py
            └── rectangle_trajectory.py
```

Wheel radius: **0.1 m**. Wheel separation: **0.4 m**.

## 2. Build and source

```bash
source /opt/ros/jazzy/setup.bash
cd ~/Documents/diff_drive_ws
colcon build --symlink-install
source install/setup.bash
```

In every new terminal, source the environment before running ROS commands:

```bash
source /opt/ros/jazzy/setup.bash
source ~/Documents/diff_drive_ws/install/setup.bash
```

## 3. Run the complete simulation

Use separate terminals for the following processes. Source each terminal as described above.

### Terminal 1 — Gazebo and controllers

```bash
ros2 launch diff_drive_description simulation.launch.py
```

This starts Gazebo, spawns the robot, starts `robot_state_publisher`, bridges `/clock`, and automatically spawns the joint state broadcaster and wheel velocity controller.

Verify that both controllers are active from another terminal:

```bash
ros2 control list_controllers
```

Expected controllers:

```text
joint_state_broadcaster     ... active
wheel_velocity_controller   ... active
```

### Terminal 2 — Kinematics

```bash
ros2 run diff_drive_control differential_drive_kinematics
```

Converts `/cmd_vel` into wheel velocity commands and publishes estimated robot velocity from `/joint_states`.

### Terminal 3 — Wheel odometry

```bash
ros2 run diff_drive_control wheel_odometry --ros-args -p use_sim_time:=true
```

Continuously estimates the robot's pose and velocity, publishes `/odom`, and broadcasts the `odom -> base_link` transform.

### Terminal 4 — RViz

```bash
rviz2 -d "$(ros2 pkg prefix --share diff_drive_description)/rviz/display.rviz" --ros-args -p use_sim_time:=true
```

Set the fixed frame to `odom`. Enable RobotModel, TF and Odometry (topic `/odom`) displays if they are not already enabled.

### Terminal 5 — Commands and monitoring

Use this terminal for the commands in the following sections.

## 4. Robot velocity commands

With the kinematics node running, publish `geometry_msgs/msg/Twist` messages to `/cmd_vel`. Linear velocity is in m/s; angular velocity is in rad/s. Positive angular Z turns left.

| Motion | Linear X | Angular Z | Left wheel (rad/s) | Right wheel (rad/s) |
|---|---:|---:|---:|---:|
| Forward | 0.5 | 0.0 | 5 | 5 |
| Reverse | -0.5 | 0.0 | -5 | -5 |
| Rotate left | 0.0 | 0.5 | -1 | 1 |
| Rotate right | 0.0 | -0.5 | 1 | -1 |
| Curve left | 0.5 | 0.5 | 4 | 6 |
| Curve right | 0.5 | -0.5 | 6 | 4 |
| Stop | 0.0 | 0.0 | 0 | 0 |

### Forward

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}"
```

### Reverse

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: -0.5}, angular: {z: 0.0}}"
```

### Rotate left in place

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.5}}"
```

### Rotate right in place

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: -0.5}}"
```

### Circular motion (left / right)

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}, angular: {z: 0.5}}"
```

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}, angular: {z: -0.5}}"
```

### Stop the robot

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.0}}"
```

**Important:** The current wheel controller retains its last command. Ending a publisher or pressing Ctrl+C does not necessarily stop the robot. Send an explicit zero velocity command.

## 5. Direct wheel velocity commands (optional testing)

These commands bypass inverse kinematics. The array order is `[left_wheel, right_wheel]`, in rad/s. Do not run competing velocity publishers during these tests.

```bash
# Forward
ros2 topic pub --once /wheel_velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [5.0, 5.0]}"

# Rotate left
ros2 topic pub --once /wheel_velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [-2.0, 2.0]}"

# Curve left
ros2 topic pub --once /wheel_velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [3.0, 7.0]}"

# Stop
ros2 topic pub --once /wheel_velocity_controller/commands std_msgs/msg/Float64MultiArray "{data: [0.0, 0.0]}"
```

## 6. Monitor robot feedback

```bash
# Running nodes and topics
ros2 node list
ros2 topic list

# Wheel positions (rad) and velocities (rad/s)
ros2 topic echo /joint_states --once

# Estimated robot linear and angular velocity
ros2 topic echo /estimated_velocity --once

# Continuous real-time estimated pose and velocity
ros2 topic echo /odom

# Single odometry measurement
ros2 topic echo /odom --once

# Estimated robot transform
ros2 run tf2_ros tf2_echo odom base_link --ros-args -p use_sim_time:=true

# Simulation clock
ros2 topic echo /clock --once
```

The `/odom` topic uses `nav_msgs/msg/Odometry`. Position is expressed in the `odom` frame, orientation is a quaternion, and twist is expressed in `base_link`. For planar motion, yaw can be obtained from quaternion components Z and W using `2 * atan2(z, w)`, wrapped to the desired angle range.

Other ROS 2 nodes can subscribe to `/odom` to consume the continuously updated pose estimate. This is wheel-based odometry, not map localisation or Gazebo ground truth.

## 7. Run the rectangular trajectory experiment

With the simulation, kinematics and odometry nodes running:

```bash
ros2 run diff_drive_control rectangle_trajectory --ros-args -p use_sim_time:=true
```

The node commands a 3 m by 2 m rectangle with four nominal 90-degree left turns. Linear speed is 0.5 m/s and turning speed is 0.5 rad/s. The intended path length is 10 m, with approximately 32.57 seconds of commanded motion in simulation time.

Wait for `Rectangle trajectory completed`, then press Ctrl+C to terminate the trajectory node. Send an explicit zero velocity command if needed.

Record `/odom` and the Gazebo pose of `diff_drive_robot` to compare estimated and actual positions. For the drift experiment, repeat five times without restarting Gazebo or odometry between laps.

The trajectory is open-loop: it uses timed velocity commands, not pose feedback or navigation goals.

## 8. Visualise the URDF without simulation

Run this separately from the Gazebo simulation:

```bash
ros2 launch diff_drive_description display.launch.py
```

This launches RViz, `robot_state_publisher` and `joint_state_publisher_gui`. Set RViz's fixed frame to `base_link` if needed. Use the joint sliders to inspect wheel transforms.

Do not run this launch file alongside `simulation.launch.py`: doing so introduces duplicate robot state publishers and competing joint state sources.

## 9. Shutdown and restart

1. Terminate any trajectory or continuous velocity publisher with Ctrl+C.
2. Send the explicit zero `/cmd_vel` command while kinematics and simulation are still running (or the direct zero wheel command if bypassing kinematics).
3. Stop RViz, wheel odometry and kinematics with Ctrl+C in their respective terminals.
4. Stop the simulation launch with Ctrl+C.

For a fresh experiment, restart the simulation and nodes in the order given in Section 3. Restarting odometry resets its local pose estimate; it does not independently reset the robot's Gazebo pose.

## 10. Troubleshooting

| Symptom | Check |
|---|---|
| Package or executable not found | Build the workspace and source `install/setup.bash`. |
| Robot does not respond to `/cmd_vel` | Check the kinematics node and active controllers. |
| No `/odom` messages | Check the wheel odometry node and `/joint_states`. |
| RViz cannot display the moving robot | Check fixed frame `odom`, simulation time and TF availability. |
| `/cmd_vel` echo shows nothing | A one-shot command may have been sent before the subscriber started. |
| Controller YAML cannot be opened | Check the absolute YAML path in the URDF Gazebo control plugin. |

The existing URDF uses a machine-specific absolute path to `config/controllers.yaml`. Update that path if the workspace is moved to another location.

## 11. Scope

The project implements velocity control, forward and inverse kinematics, wheel odometry and experimental validation. It does not implement goal-position control, map localisation, path planning or obstacle avoidance. The estimated pose can drift from the actual robot pose over time.
