import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class RectangleTrajectory(Node):

    def __init__(self):
        super().__init__('rectangle_trajectory')

        self.cmd_vel_publisher = self.create_publisher(
            Twist, '/cmd_vel', 10
        )

        # Each movement: (linear velocity, angular velocity, duration)
        self.movements = [
            (0.5, 0.0, 6.0),
            (0.0, 0.5, math.pi),
            (0.5, 0.0, 4.0),
            (0.0, 0.5, math.pi),
            (0.5, 0.0, 6.0),
            (0.0, 0.5, math.pi),
            (0.5, 0.0, 4.0),
            (0.0, 0.5, math.pi)
        ]

        self.current_step = 0
        self.start_time = None

        self.timer = self.create_timer(
            0.01, self.timer_callback
        )

        self.get_logger().info('Rectangle trajectory node started')

    def timer_callback(self):

        if self.current_step >= len(self.movements):
            self.cmd_vel_publisher.publish(Twist())
            self.timer.cancel()
          
            self.get_logger().info('Rectangle trajectory completed')
            return

        current_time = self.get_clock().now()

        if self.start_time is None:
            if self.cmd_vel_publisher.get_subscription_count() == 0:
                return

            self.start_time = current_time

            self.get_logger().info(
                f'Starting movement {self.current_step + 1}'
            )

        elapsed_time = (
            current_time - self.start_time
        ).nanoseconds / 1e9

        v, omega, duration = self.movements[self.current_step]

        if elapsed_time >= duration:
            self.cmd_vel_publisher.publish(Twist())

            self.current_step += 1
            self.start_time = None
            return

        msg = Twist()
        msg.linear.x = v
        msg.angular.z = omega

        self.cmd_vel_publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)

    node = RectangleTrajectory()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        if rclpy.ok():
            node.cmd_vel_publisher.publish(Twist())

        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()