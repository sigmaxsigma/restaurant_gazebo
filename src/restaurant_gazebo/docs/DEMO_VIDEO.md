# 5-Minute Demonstration Video

**Artifact:** `videos/restaurant_5min_demo.mp4` at the workspace root.  
**Reproduction script:** `scripts/run_5min_demo.sh`  
**Recorder:** `scripts/record_demo.py` (PIL screen capture + OpenCV MP4 writer)  
**Goal driver:** `scripts/demo_goals.py`

The script starts a nested `Xephyr` display, launches the full navigation stack with an isolated `ROS_DOMAIN_ID` and `GAZEBO_MASTER_URI`, publishes a sequence of delivery goals, records 300 seconds at 6 FPS, and then cleans up all child processes. It therefore does not disturb an existing Gazebo/RViz session on the user's normal display.

---

## Reproduce

```bash
cd ~/restaurant_ws
source setup_restaurant.bash
bash src/restaurant_gazebo/scripts/run_5min_demo.sh
```

Optional overrides:

```bash
DEMO_DISPLAY=:100 DEMO_ROS_DOMAIN_ID=66 DEMO_GAZEBO_PORT=11366 \
  bash src/restaurant_gazebo/scripts/run_5min_demo.sh
```

Outputs:

```text
videos/restaurant_5min_demo.mp4
videos/demo_launch.log
videos/demo_goals.log
videos/recorder.log
videos/xephyr.log
```

---

## Storyboard (5:00)

| Time | Scene | What to show | Narration / on-screen point |
|---|---|---|---|
| 00:00–00:25 | Workspace overview | Open `README.md` and show the architecture diagram | Project goal, ROS 2 Humble + Gazebo Classic, mandatory requirements |
| 00:25–00:55 | Robot and world | Gazebo view of the waiter robot in `restaurant.world` | Parameterized waiter model, LiDAR, IMU, tables, kitchen, booths |
| 00:55–01:30 | Control stack | Terminal running `ros2 control list_controllers` and `list_hardware_interfaces` | `joint_state_broadcaster` and `diff_drive_controller` active; wheel velocity interfaces |
| 01:30–02:00 | Noisy sensors | `ros2 topic echo /joint_states/noisy` and `/odom/noisy` | Encoder noise is deliberately injected; raw odometry is not trusted directly |
| 02:00–02:30 | EKF fusion | `ros2 topic echo /odometry/filtered`; `tf2_echo odom base_footprint` | EKF fuses noisy odometry with IMU yaw rate and owns `odom -> base_footprint` |
| 02:30–03:20 | Navigation goal 1 | RViz `2D Goal Pose` or `demo_goals.py` first goal `(1.5, 0)` | Saved map loaded by `map_server`, AMCL gives `map -> odom`, Nav2 drives the robot |
| 03:20–04:10 | Navigation goals 2–3 | Goals `(3.0, 0)` and `(4.5, 0)` | Dynamic obstacle and varying floor zones; costmaps and recovery behavior |
| 04:10–04:40 | Return goal | Goal `(0.5, 0)` | Robot returns through the aisle; filtered odometry remains smooth |
| 04:40–05:00 | Verification summary | Show node list, TF tree, and final terminal status | Requirements complete: control, fusion, mapping, AMCL, Nav2, docs, Git, video |

---

## Manual recording alternative

If you prefer to record your own desktop:

```bash
source ~/restaurant_ws/setup_restaurant.bash
ros2 launch restaurant_gazebo restaurant_navigation.launch.py gui:=true rviz:=true
```

In a second terminal:

```bash
source ~/restaurant_ws/setup_restaurant.bash
python3 ~/restaurant_ws/src/restaurant_gazebo/scripts/demo_goals.py --interval 48 --repeat 2
```

Use any screen recorder and follow the storyboard above. Keep the final video at:

```text
~/restaurant_ws/videos/restaurant_5min_demo.mp4
```
