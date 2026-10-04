
import sys
from example_interfaces.msg import Int64
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Empty


class Waypoint(Node):
    """
    Main controller node of this projrct.

    Publishes
    ---------
    ######


    Parameters
    ----------
    frequency: Integer - cycles per second at which program runs

    Services
    --------
    toggle
    load

    Subscribes
    ----------
    turtle1/pose

    """

    def __init__(self):
        """Create MyNode."""
        super().__init__('waypoint')
        self.get_logger().info('Waypoint Node')\

        #BEGIN_CITAION [1]
        self.declare_parameter('frequency', 100)
        self._freq = self.get_parameter('frequency').value #use default value of 100, otherwise 
        self._pub = self.create_publisher(Int64, 'count', 10)
        self._tmr = self.create_timer(self._freq, self.timer_callback)
        #self._srv = self.create_service(Empty, 'toggle', self.toggle_callback)
        #END_CITAION [1]


    #BEGIN_CITATION [3]
    def timer_callback(self):
        self.get_logger().debug('Timer!!!')
    #BEGIN_CITATION [3]



def main(args=None):
    """Entrypoint for the mynode ROS node."""
    try:
        with rclpy.init(args=args):
            node = Waypoint()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main(sys.argv)