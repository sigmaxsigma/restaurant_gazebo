#include <cmath>
#include <memory>
#include <random>

#include "rclcpp/rclcpp.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "sensor_msgs/msg/joint_state.hpp"

// Simulates realistic wheel-encoder/odometry noise on top of the clean
// ros2_control differential-drive odometry. The noisy odometry is what the
// robot_localization EKF fuses together with the simulated IMU.
class NoisyEncoderNode : public rclcpp::Node
{
public:
  NoisyEncoderNode()
  : Node("noisy_encoder_node"), rng_(std::random_device{}())
  {
    this->declare_parameter<double>("joint_pos_stddev", 0.005);
    this->declare_parameter<double>("joint_vel_stddev", 0.02);
    this->declare_parameter<double>("odom_vx_stddev", 0.015);
    this->declare_parameter<double>("odom_vyaw_stddev", 0.03);

    joint_pos_stddev_ = this->get_parameter("joint_pos_stddev").as_double();
    joint_vel_stddev_ = this->get_parameter("joint_vel_stddev").as_double();
    odom_vx_stddev_ = this->get_parameter("odom_vx_stddev").as_double();
    odom_vyaw_stddev_ = this->get_parameter("odom_vyaw_stddev").as_double();

    noisy_joint_pub_ = this->create_publisher<sensor_msgs::msg::JointState>(
      "/joint_states/noisy", 10);
    noisy_odom_pub_ = this->create_publisher<nav_msgs::msg::Odometry>(
      "/odom/noisy", 10);

    joint_sub_ = this->create_subscription<sensor_msgs::msg::JointState>(
      "/joint_states", 10,
      std::bind(&NoisyEncoderNode::jointCallback, this, std::placeholders::_1));

    odom_sub_ = this->create_subscription<nav_msgs::msg::Odometry>(
      "/diff_drive_controller/odom", 10,
      std::bind(&NoisyEncoderNode::odomCallback, this, std::placeholders::_1));

    RCLCPP_INFO(
      this->get_logger(),
      "NoisyEncoderNode started: /joint_states -> /joint_states/noisy, "
      "/diff_drive_controller/odom -> /odom/noisy");
  }

private:
  double sampleNoise(double stddev)
  {
    if (stddev <= 0.0) {
      return 0.0;
    }
    std::normal_distribution<double> dist(0.0, stddev);
    return dist(rng_);
  }

  void jointCallback(const sensor_msgs::msg::JointState::SharedPtr msg)
  {
    auto noisy_msg = *msg;
    for (auto & value : noisy_msg.position) {
      value += sampleNoise(joint_pos_stddev_);
    }
    for (auto & value : noisy_msg.velocity) {
      value += sampleNoise(joint_vel_stddev_);
    }
    noisy_joint_pub_->publish(noisy_msg);
  }

  void odomCallback(const nav_msgs::msg::Odometry::SharedPtr msg)
  {
    auto noisy_odom = *msg;
    const rclcpp::Time current_stamp(msg->header.stamp);

    const double vx_noisy = msg->twist.twist.linear.x + sampleNoise(odom_vx_stddev_);
    const double vyaw_noisy = msg->twist.twist.angular.z + sampleNoise(odom_vyaw_stddev_);

    if (!initialized_) {
      x_ = msg->pose.pose.position.x;
      y_ = msg->pose.pose.position.y;
      const auto & q = msg->pose.pose.orientation;
      yaw_ = std::atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z));
      last_stamp_ = current_stamp;
      initialized_ = true;
    } else {
      const double dt = (current_stamp - last_stamp_).seconds();
      if (dt > 0.0 && dt < 1.0) {
        x_ += vx_noisy * std::cos(yaw_) * dt;
        y_ += vx_noisy * std::sin(yaw_) * dt;
        yaw_ += vyaw_noisy * dt;
      }
      last_stamp_ = current_stamp;
    }

    noisy_odom.header.stamp = current_stamp;
    noisy_odom.header.frame_id = "odom";
    noisy_odom.child_frame_id = "base_footprint";

    noisy_odom.pose.pose.position.x = x_;
    noisy_odom.pose.pose.position.y = y_;
    noisy_odom.pose.pose.position.z = 0.0;
    noisy_odom.pose.pose.orientation.x = 0.0;
    noisy_odom.pose.pose.orientation.y = 0.0;
    noisy_odom.pose.pose.orientation.z = std::sin(yaw_ * 0.5);
    noisy_odom.pose.pose.orientation.w = std::cos(yaw_ * 0.5);

    noisy_odom.twist.twist.linear.x = vx_noisy;
    noisy_odom.twist.twist.angular.z = vyaw_noisy;

    noisy_odom.pose.covariance[0] = 0.02;
    noisy_odom.pose.covariance[7] = 0.02;
    noisy_odom.pose.covariance[35] = 0.05;
    noisy_odom.twist.covariance[0] = odom_vx_stddev_ * odom_vx_stddev_;
    noisy_odom.twist.covariance[7] = 0.001;
    noisy_odom.twist.covariance[35] = odom_vyaw_stddev_ * odom_vyaw_stddev_;

    noisy_odom_pub_->publish(noisy_odom);
  }

  std::mt19937 rng_;
  double joint_pos_stddev_;
  double joint_vel_stddev_;
  double odom_vx_stddev_;
  double odom_vyaw_stddev_;

  bool initialized_ = false;
  double x_ = 0.0;
  double y_ = 0.0;
  double yaw_ = 0.0;
  rclcpp::Time last_stamp_;

  rclcpp::Publisher<sensor_msgs::msg::JointState>::SharedPtr noisy_joint_pub_;
  rclcpp::Publisher<nav_msgs::msg::Odometry>::SharedPtr noisy_odom_pub_;
  rclcpp::Subscription<sensor_msgs::msg::JointState>::SharedPtr joint_sub_;
  rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr odom_sub_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<NoisyEncoderNode>());
  rclcpp::shutdown();
  return 0;
}
