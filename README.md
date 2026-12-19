# Restaurant Waiter Robot — ROS 2 Graduation Project

**Environment:** Ubuntu 22.04 · ROS 2 Humble · Gazebo Classic · `ros2_control` · `robot_localization` · `slam_toolbox` · Nav2

A restaurant waiter-robot navigation project built around a parameterized differential-drive waiter model, a complex restaurant world, noisy wheel encoders, EKF sensor fusion, SLAM mapping, AMCL localization, and Nav2 autonomous delivery. The original Gazebo Classic navigation setup is preserved as a fallback while the mandatory `ros2_control` pipeline is the default.

> The downloaded specification references Gazebo Ignition. This implementation keeps the already-working ROS 2 Humble + Gazebo Classic robot/world and adapts the required control, sensor-fusion, documentation, and demo artifacts to that stack instead of discarding the working project.

---

## 1. Architecture

```text
Gazebo Classic: restaurant.world
  ├─ waiter robot (URDF/XACRO)
  │   ├─ 2D LiDAR -> /scan_raw -> scan_filter -> /scan
  │   ├─ noisy IMU -> /imu/data
  │   ├─ RGB camera -> /camera/image_raw
  │   └─ ros2_control hardware: left/right wheel velocity interfaces
  └─ dynamic_obstacle_cart -> /dynamic_obstacle/cmd_vel
                  |
                  v
controller_manager (50 Hz)
  ├─ joint_state_broadcaster -> /joint_states
  └─ diff_drive_controller   -> /diff_drive_controller/odom
                             <- /diff_drive_controller/cmd_vel_unstamped
                  |
                  v
noisy_encoder_node (C++)
  ├─ /joint_states/noisy
  └─ /odom/noisy  (noisy twist + drifting pose)
                  |
                  v
robot_localization / ekf_filter_node (20 Hz)
  ├─ fuses /odom/noisy (vx, vyaw) + /imu/data (vyaw)
  ├─ publishes /odometry/filtered
  └─ publishes TF: odom -> base_footprint
                  |
      +-----------+----------------------------+
      | Mapping mode                           | Navigation mode
      v                                        v
slam_toolbox                             map_server + amcl
  ├─ /map                                  ├─ TF: map -> odom
  └─ TF: map -> odom                       └─ Nav2 servers
                                              ├─ planner_server
                                              ├─ controller_server
                                              ├─ velocity_smoother
                                              └─ bt_navigator
```

**Important:** SLAM and AMCL/Nav2 are never launched together. Mapping uses `restaurant_mapping.launch.py`; navigation uses `restaurant_navigation.launch.py`.

### TF tree

```text
map
 └── odom                 published by slam_toolbox (mapping) or amcl (navigation)
      └── base_footprint  published by ekf_filter_node
           ├── base_link
           ├── laser_frame
           ├── imu_link
           └── wheel links
```

---

## 2. Requirements Traceability

| PDF requirement | Implementation | Where to verify |
|---|---|---|
| Parameterized differential-drive waiter robot | `src/restaurant_gazebo/urdf/waiter_robot.urdf.xacro` | `xacro` renders both control and legacy modes |
| LiDAR + IMU + camera sensors | Same XACRO; `/scan_raw`, `/imu/data`, `/camera/image_raw` | `ros2 topic list` |
| `ros2_control` hardware interface | `gazebo_ros2_control/GazeboSystem` in XACRO | `ros2 control list_hardware_interfaces` |
| `joint_state_broadcaster` + `diff_drive_controller` | `launch/control.launch.py`, `params/controllers.yaml` | `ros2 control list_controllers` |
| Noisy encoder joint states and odometry | `src/noisy_encoder_node.cpp` | `/joint_states/noisy`, `/odom/noisy` |
| Noisy IMU | XACRO Gazebo IMU sensor with Gaussian noise | `/imu/data` |
| `robot_localization` EKF fusion | `params/ekf.yaml` | `/odometry/filtered`, `ros2 run tf2_ros tf2_echo odom base_footprint` |
| Complex world: long aisle, symmetric tables/booths, narrow kitchen passage, dynamic obstacle, varying textures | `worlds/restaurant.world` | `dynamic_obstacle_cart`, central aisle, mirrored table/booth layout, `Gazebo/WoodFloor`, `Gazebo/CeilingTiled`, `Gazebo/Footway`, `Gazebo/Wood` |
| SLAM map | `restaurant_mapping.launch.py`, `params/slam_toolbox_mapping.yaml`, `maps/restaurant_map.*` | `ros2 node list | grep slam_toolbox` |
| AMCL + saved-map localization | `restaurant_navigation.launch.py` | `ros2 run tf2_ros tf2_echo map odom` |
| Nav2 autonomous navigation | `params/nav2_params.yaml`, `goal_bridge.py` | `/navigate_to_pose` action succeeds |
| Exactly 5 RViz displays | `rviz/restaurant.rviz` | Map, LaserScan, RobotModel, TF, Path |
| README | This file | — |
| Technical report | `src/restaurant_gazebo/docs/TECHNICAL_REPORT.md` | — |
| Git repository | `git init` at workspace root | `git status` |
| 5-minute demo video | `videos/restaurant_5min_demo.mp4` and `src/restaurant_gazebo/docs/DEMO_VIDEO.md` | — |

---

## 3. Setup

### 3.1 One-command environment

Every new terminal must run:

```bash
source ~/restaurant_ws/setup_restaurant.bash
```

This sources, in order:

1. `/opt/ros/humble/setup.bash`
2. `/home/khaled/ros2_humble_extra/setup.bash` (user-owned `ros2_control` packages installed without `sudo`)
3. `/home/khaled/restaurant_ws/install/setup.bash`

### 3.2 Build

```bash
cd ~/restaurant_ws
source /home/khaled/ros2_humble_extra/setup.bash
colcon build --packages-select restaurant_gazebo --cmake-args -DCMAKE_BUILD_TYPE=Release
source ~/restaurant_ws/setup_restaurant.bash
```

---

## 4. Launch Commands

### 4.1 Simulation + control only

```bash
source ~/restaurant_ws/setup_restaurant.bash
ros2 launch restaurant_gazebo restaurant_sim.launch.py gui:=true
```

This starts Gazebo Classic, the waiter robot, `ros2_control`, the noisy encoder node, the EKF, and the LiDAR scan filter.

Headless:

```bash
ros2 launch restaurant_gazebo restaurant_sim.launch.py gui:=false
```

### 4.2 SLAM mapping

```bash
source ~/restaurant_ws/setup_restaurant.bash
ros2 launch restaurant_gazebo restaurant_mapping.launch.py gui:=true rviz:=true
```

Drive the robot manually in another terminal:

```bash
source ~/restaurant_ws/setup_restaurant.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
  --ros-args -r /cmd_vel:=/diff_drive_controller/cmd_vel_unstamped
```

Or run the deterministic two-position sweep used for map capture:

```bash
source ~/restaurant_ws/setup_restaurant.bash
python3 ~/restaurant_ws/src/restaurant_gazebo/scripts/slam_explore.py
```

Save the map while SLAM is still running:

```bash
source ~/restaurant_ws/setup_restaurant.bash
ros2 run nav2_map_server map_saver_cli \
  -f ~/restaurant_ws/src/restaurant_gazebo/maps/restaurant_map \
  --ros-args -p use_sim_time:=true
```

Do **not** run Nav2/AMCL in this mode.

### 4.3 Navigation (saved map + AMCL + Nav2)

```bash
source ~/restaurant_ws/setup_restaurant.bash
ros2 launch restaurant_gazebo restaurant_navigation.launch.py gui:=true rviz:=true
```

Headless verification:

```bash
ros2 launch restaurant_gazebo restaurant_navigation.launch.py gui:=false rviz:=false
```

Send a goal from RViz with **2D Goal Pose**, or from the terminal:

```bash
ros2 topic pub --once /goal_pose geometry_msgs/msg/PoseStamped \
  "{header: {frame_id: map}, pose: {position: {x: 1.5, y: 0.0, z: 0.0}, orientation: {w: 1.0}}}"
```

---

## 5. Verification Commands

```bash
source ~/restaurant_ws/setup_restaurant.bash

# Controllers
ros2 control list_controllers
ros2 control list_hardware_interfaces

# Sensor-fusion topics
ros2 topic list | grep -E 'joint_states|odom|imu|scan|camera'
ros2 topic echo --once /odometry/filtered

# TF chain
ros2 run tf2_ros tf2_echo map odom
ros2 run tf2_ros tf2_echo odom base_footprint

# Motion check from the controller command to filtered odometry
ros2 topic pub -r 20 /diff_drive_controller/cmd_vel_unstamped \
  geometry_msgs/msg/Twist '{linear: {x: 0.15}, angular: {z: 0.0}}'

# Nav2 nodes
ros2 node list | grep -E 'amcl|map_server|bt_navigator|controller_server|planner_server|velocity_smoother|ekf_filter'
```

Expected: both controllers are `active`, `odom -> base_footprint` is published by `ekf_filter_node`, `map -> odom` is published by `amcl` in navigation mode, and no `slam_toolbox` node is present during navigation.

---

## 6. Demo Video

A 5-minute capture can be reproduced with:

```bash
bash ~/restaurant_ws/src/restaurant_gazebo/scripts/run_5min_demo.sh
```

It uses a nested `Xephyr` display, an isolated ROS domain/Gazebo master, publishes delivery goals, and records `videos/restaurant_5min_demo.mp4`. See `src/restaurant_gazebo/docs/DEMO_VIDEO.md` for the storyboard and manual instructions.

---

## 7. Fallback

The original working Gazebo Classic navigation files were preserved before the control-stack work:

- `src/restaurant_gazebo/launch/old_pre_control/`
- `src/restaurant_gazebo/urdf/waiter_robot_pre_control.urdf.xacro`
- `src/restaurant_gazebo/params/nav2_params_pre_control.yaml`
- `src/restaurant_gazebo/worlds/restaurant_pre_control.world`

The current XACRO also retains a legacy `libgazebo_ros_diff_drive.so` branch guarded by `use_ros2_control=false`.
