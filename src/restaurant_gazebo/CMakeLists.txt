cmake_minimum_required(VERSION 3.8)
project(restaurant_gazebo)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(nav_msgs REQUIRED)

add_executable(noisy_encoder_node src/noisy_encoder_node.cpp)
ament_target_dependencies(noisy_encoder_node rclcpp sensor_msgs nav_msgs)

install(TARGETS
  noisy_encoder_node
  DESTINATION lib/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  # the following line skips the linter which checks for copyrights
  # comment the line when a copyright and license is added to all source files
  set(ament_cmake_copyright_FOUND TRUE)
  # the following line skips cpplint (only works in a git repo)
  # comment the line when this package is in a git repo and when
  # a copyright and license is added to all source files
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

install(DIRECTORY
  launch
  worlds
  urdf
  config
  params
  rviz
  maps
  scripts
  docs
  videos
  DESTINATION share/${PROJECT_NAME}
  PATTERN "old" EXCLUDE
  PATTERN "old_pre_control" EXCLUDE
)

# Install python scripts as executables (optional helpers)
install(PROGRAMS
  scripts/filter_scan.py
  scripts/auto_scan.py
  scripts/delivery_demo.py
  scripts/full_exploration.py
  scripts/generate_cafe.py
  scripts/generate_map.py
  scripts/generate_restaurant.py
  scripts/widen_restaurant.py
  scripts/goal_bridge.py
  scripts/dynamic_obstacle_driver.py
  scripts/record_demo.py
  scripts/demo_goals.py
  scripts/slam_explore.py
  scripts/run_5min_demo.sh
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
