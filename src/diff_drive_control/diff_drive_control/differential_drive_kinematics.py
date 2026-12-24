import rclpy
from rclpy.node import Node
from geometry_msgs.msg  import Twist
from std_msgs.msg import Float64MultiArray
from sensor_msgs.msg import JointState

class DifferentialDriveKinematics(Node):
    def __init__(self):
        super().__init__('differential_drive_kinematics')

        self.wheel_radius = 0.1
        self.wheel_seperation = 0.4

        self.cmd_vel_subscriber = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10  
        )

        self.wheel_velocity_publisher = self.create_publisher(
            Float64MultiArray,
            '/wheel_velocity_controller/commands',
            10
        )

        self.joint_state_subscriber = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )
        
        self.robot_velocity_publisher = self.create_publisher(
            Twist,
            '/estimated_velocity',
            10
        )

        self.get_logger().info('Kinematics node started')

    def cmd_vel_callback(self, msg):

        v = msg.linear.x
        omega = msg.angular.z

        left_wheel = (
            v - omega * self.wheel_seperation / 2
        )/ self.wheel_radius

        right_wheel = (
             v + omega * self.wheel_seperation / 2
        )/ self.wheel_radius

        wheel_msg = Float64MultiArray()
        wheel_msg.data = [left_wheel, right_wheel]

        self.wheel_velocity_publisher.publish(wheel_msg)


    def joint_state_callback(self, msg):

        left_index = msg.name.index('left_wheel_joint')
        right_index = msg.name.index('right_wheel_joint')

        left_wheel = msg.velocity[left_index]
        right_wheel = msg.velocity[right_index]

        v = self.wheel_radius * (
            right_wheel + left_wheel
        )/2

        omega =  self.wheel_radius * (
            right_wheel - left_wheel
        ) / self.wheel_seperation

        velocity_msg = Twist()

        velocity_msg.linear.x = v
        velocity_msg.angular.z = omega

        self.robot_velocity_publisher.publish(velocity_msg)

def main(args=None):
    rclpy.init(args=args)
    node = DifferentialDriveKinematics()
    rclpy.spin(node)
    node.destroy_node
    rclpy.shutdown


if __name__ == '__main__':
    main()
