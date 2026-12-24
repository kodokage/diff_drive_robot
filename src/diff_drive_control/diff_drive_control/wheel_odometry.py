import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


class WheelOdometry(Node):

    def __init__(self):
        super().__init__('wheel_odometry')

        self.wheel_radius = 0.1
        self.wheel_separation = 0.4

        # Estimated robot pose
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0

        # Previous wheel positions
        self.previous_left = None
        self.previous_right = None

        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.odom_publisher = self.create_publisher(
            Odometry,
            '/odom',
            10
        )

        self.tf_broadcaster = TransformBroadcaster(self)

        self.get_logger().info('Wheel odometry node started')

    def joint_state_callback(self, msg):

        left_index = msg.name.index('left_wheel_joint')
        right_index = msg.name.index('right_wheel_joint')

        left_position = msg.position[left_index]
        right_position = msg.position[right_index]

        # Initialise previous wheel positions
        if self.previous_left is None:
            self.previous_left = left_position
            self.previous_right = right_position
            return

        # Wheel angular displacement
        delta_left = left_position - self.previous_left
        delta_right = right_position - self.previous_right

        # Wheel linear displacement
        ds_left = self.wheel_radius * delta_left
        ds_right = self.wheel_radius * delta_right

        # Robot displacement and orientation change
        ds = (ds_right + ds_left) / 2.0

        dtheta = (
            ds_right - ds_left
        ) / self.wheel_separation

        # Update robot pose
        self.x += ds * math.cos(self.theta + dtheta / 2.0)
        self.y += ds * math.sin(self.theta + dtheta / 2.0)
        self.theta += dtheta

        # Store wheel positions for the next callback
        self.previous_left = left_position
        self.previous_right = right_position

        # Measured wheel angular velocities
        left_velocity = msg.velocity[left_index]
        right_velocity = msg.velocity[right_index]

        # Forward kinematics
        v = self.wheel_radius * (
            right_velocity + left_velocity
        ) / 2.0

        omega = self.wheel_radius * (
            right_velocity - left_velocity
        ) / self.wheel_separation

        # Publish odometry and TF
        self.publish_odometry(msg.header.stamp, v, omega)
        self.publish_transform(msg.header.stamp)

    def publish_odometry(self, stamp, v, omega):

        odom_msg = Odometry()

        odom_msg.header.stamp = stamp
        odom_msg.header.frame_id = 'odom'
        odom_msg.child_frame_id = 'base_link'

        # Robot position
        odom_msg.pose.pose.position.x = self.x
        odom_msg.pose.pose.position.y = self.y
        odom_msg.pose.pose.position.z = 0.0

        # Robot orientation
        odom_msg.pose.pose.orientation.x = 0.0
        odom_msg.pose.pose.orientation.y = 0.0
        odom_msg.pose.pose.orientation.z = math.sin(
            self.theta / 2.0
        )
        odom_msg.pose.pose.orientation.w = math.cos(
            self.theta / 2.0
        )

        # Robot velocity
        odom_msg.twist.twist.linear.x = v
        odom_msg.twist.twist.angular.z = omega

        self.odom_publisher.publish(odom_msg)

    def publish_transform(self, stamp):

        transform = TransformStamped()

        transform.header.stamp = stamp
        transform.header.frame_id = 'odom'
        transform.child_frame_id = 'base_link'

        # Translation
        transform.transform.translation.x = self.x
        transform.transform.translation.y = self.y
        transform.transform.translation.z = 0.0

        # Rotation
        transform.transform.rotation.x = 0.0
        transform.transform.rotation.y = 0.0
        transform.transform.rotation.z = math.sin(
            self.theta / 2.0
        )
        transform.transform.rotation.w = math.cos(
            self.theta / 2.0
        )

        self.tf_broadcaster.sendTransform(transform)


def main(args=None):
    rclpy.init(args=args)
    node = WheelOdometry()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
