#!/usr/bin/env bash
# Record a 5-minute restaurant navigation demo in an isolated nested display.
# Outputs: videos/restaurant_5min_demo.mp4 plus logs in videos/.

# ROS setup files reference optional variables, so do not enable `set -u`.
set -o pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
PKG="$ROOT/src/restaurant_gazebo"
mkdir -p "$ROOT/videos"

DISPLAY_NUM="${DEMO_DISPLAY:-:99}"
ROS_DOMAIN="${DEMO_ROS_DOMAIN_ID:-65}"
GAZEBO_PORT="${DEMO_GAZEBO_PORT:-11365}"

XEPHYR_PID=""
LAUNCH_PID=""
GOALS_PID=""
REC_PID=""

cleanup() {
  [ -n "$REC_PID" ] && kill "$REC_PID" 2>/dev/null || true
  [ -n "$GOALS_PID" ] && kill "$GOALS_PID" 2>/dev/null || true
  [ -n "$LAUNCH_PID" ] && kill -INT "$LAUNCH_PID" 2>/dev/null || true
  sleep 3
  [ -n "$XEPHYR_PID" ] && kill "$XEPHYR_PID" 2>/dev/null || true
}
trap cleanup EXIT

Xephyr "$DISPLAY_NUM" -screen 1280x720x24 -ac -nolisten tcp \
  > "$ROOT/videos/xephyr.log" 2>&1 &
XEPHYR_PID=$!
sleep 3

export DISPLAY="$DISPLAY_NUM"
export ROS_DOMAIN_ID="$ROS_DOMAIN"
export GAZEBO_MASTER_URI="http://127.0.0.1:$GAZEBO_PORT"
source "$ROOT/setup_restaurant.bash"

ros2 launch restaurant_gazebo restaurant_navigation.launch.py gui:=true rviz:=true \
  > "$ROOT/videos/demo_launch.log" 2>&1 &
LAUNCH_PID=$!

echo "Waiting for Gazebo, AMCL and Nav2 to become ready..."
sleep 50

python3 "$PKG/scripts/demo_goals.py" --interval 48 --repeat 2 \
  > "$ROOT/videos/demo_goals.log" 2>&1 &
GOALS_PID=$!

python3 "$PKG/scripts/record_demo.py" \
  --output "$ROOT/videos/restaurant_5min_demo.mp4" \
  --seconds 300 --fps 6 \
  > "$ROOT/videos/recorder.log" 2>&1 &
REC_PID=$!

echo "Recording $ROOT/videos/restaurant_5min_demo.mp4 (300 seconds)..."
wait "$REC_PID"
echo "Demo video complete."
