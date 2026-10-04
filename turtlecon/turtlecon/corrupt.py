
import sys

from example_interfaces.msg import Int64
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Empty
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
        self.declare_parameter('noise', 0.00) #--ros-args -p noise:=0.50
        self._inc = self.get_parameter('noise').value 
        #BEGIN_CITATION [4][5]
        self.pure_cmd_vel_sub = self.create_subscription(Twist, 'pure_cmd_vel', self.corrupt_callback, 10) #Type,Name, Subscriber callback, Qos
        self.cmd_vel_pub = self.create_publisher(Twist,'cmd_vel', 10) 
        #BEGIN_CITATION [4][5]

    def corrupt_callback(self,twist_msg):
        #BEGIN_CITATION [6]
        noise = np.random.normal(0,1,100)
        print(noise)
        #END_CITATION [6]


def main(args=None):
    """Entrypoint for the corrupt node ROS node."""
    try:
        with rclpy.init(args=args):
            node = Corrupt()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main(sys.argv)