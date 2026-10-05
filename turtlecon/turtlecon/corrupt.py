
import sys

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
import numpy as np

from geometry_msgs.msg import Twist

class Corrupt(Node):
    """
    Node that adds noise (corrupts) to velocity commands.

    Publishes
    ---------
    turtle1/cmd_vel : corrupted velocity

    Parameters
    ----------
    noise value

    Subscribes
    ----------
    pure_cmd_vel

    """

    def __init__(self):
        """Create Node."""
        super().__init__('corrupt')
        self.get_logger().info('Corrupt Node')
        self.declare_parameter('noise', 0.50) #--ros-args -p noise:=0.50
        self._noise = self.get_parameter('noise').value 
        #BEGIN_CITATION [4][5]
        self.pure_cmd_vel_sub = self.create_subscription(Twist, 'pure_cmd_vel', self.corrupt_callback, 10) #Type,Name, Subscriber callback, Qos
        self.corrupt_cmd_vel_pub = self.create_publisher(Twist,'cmd_vel', 10) 
        #BEGIN_CITATION [4][5]

    def corrupt_callback(self,twist_msg):
        
        #BEGIN_CITATION [8]
        linear_x = twist_msg.linear.x
        linear_y = twist_msg.linear.y
        linear_z = twist_msg.linear.z
        angular_x = twist_msg.angular.x
        angular_y = twist_msg.angular.y
        angular_z = twist_msg.angular.z
        #END_CITATION [8]

        #BEGIN_CITATION [6]
        linear_noise_x = np.random.normal(0, self._noise * np.abs(linear_x)) #mean, SD
        linear_noise_y = np.random.normal(0, self._noise * np.abs(linear_y))
        linear_noise_z = np.random.normal(0, self._noise * np.abs(linear_z))
        angular_noise_x = np.random.normal(0, self._noise * np.abs(angular_x))
        angular_noise_y = np.random.normal(0, self._noise * np.abs(angular_y))
        angular_noise_z = np.random.normal(0, self._noise * np.abs(angular_z))
        #END_CITATION [6]

        #BEGIN_CITATION [9]
        corrupt_velocities_msg = Twist()
        #END_CITATION [9]

        corrupt_velocities_msg.linear.x = linear_x + linear_noise_x
        corrupt_velocities_msg.linear.y = linear_y + linear_noise_y
        corrupt_velocities_msg.linear.z = linear_z + linear_noise_z
        corrupt_velocities_msg.angular.x = angular_x + angular_noise_x
        corrupt_velocities_msg.angular.y = angular_y + angular_noise_y
        corrupt_velocities_msg.angular.z = angular_z + angular_noise_z

        self.corrupt_cmd_vel_pub.publish(corrupt_velocities_msg)


        
        


def main(args=None):
    """Entrypoint for the corrupt ROS node"""
    try:
        with rclpy.init(args=args):
            node = Corrupt()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main(sys.argv)