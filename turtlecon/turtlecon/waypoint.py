
import sys
from example_interfaces.msg import Int64
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Empty

from geometry_msgs.msg import Twist

class Waypoint(Node):
    """
    Main controller node of this projrct.

    Publishes
    ---------
    pure_cmd_vel

    Parameters
    ----------
    frequency: cycles per second at which program runs

    Services
    --------
    toggle
    load

    Subscribes
    ----------
    turtle1/pose

    """

    def __init__(self):
        """Create Waypoint Node."""
        super().__init__('waypoint')
        self.get_logger().info('Waypoint Node')

        self.moving = False #(Stopped default)
        #ros2 service call /toggle std_srvs/srv/Empty "{}"
        self.toggle_srv = self.create_service(Empty, 'toggle', self.toggle_callback) #type, name, and callback
        

        #BEGIN_CITAION [1]
        self.declare_parameter('frequency', 100)
        self._freq = self.get_parameter('frequency').value #--ros-args -p frequency:=100.0
        self.pure_cmd_vel_pub = self.create_publisher(Twist, 'pure_cmd_vel', 10)
        self._tmr = self.create_timer(1/self._freq, self.timer_callback) # T=1/f
        #END_CITAION [1]


    #BEGIN_CITATION [3]
    def timer_callback(self):
        if self.moving == True:
            self.get_logger().debug('Timer!!!')
    #BEGIN_CITATION [3]

    def toggle_callback(self, request, response):
        if self.moving == False:
            self.moving = True
            self.get_logger().info('Toggle switched to True')
        else: 
            self.moving = False
            self.get_logger().info('Stopping')

        return response

def main(args=None):
    """Entrypoint for the waypoint ROS node."""
    try:
        with rclpy.init(args=args):
            node = Waypoint()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass

if __name__ == '__main__':
    main(sys.argv)