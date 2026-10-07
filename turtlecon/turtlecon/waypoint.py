
import sys
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_srvs.srv import Empty
from turtle_interfaces.srv import LoadWaypoints

from geometry_msgs.msg import Twist
from turtlesim_msgs.msg import Pose

from turtlesim_msgs.srv import TeleportAbsolute, SetPen

import numpy as np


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
        self.waypoints = []
        self.current_waypoint = 0
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_theta = 0.0
        #ros2 service call /toggle std_srvs/srv/Empty "{}"
        self.toggle_srv = self.create_service(Empty, 'toggle', self.toggle_callback) #type, name, and callback
        self.load_srv = self.create_service(LoadWaypoints, 'load', self.load_callback) #type, name, and callback

        self.turtle_pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.turtle_pose_callback,10) #get pose from turtlesim

        self.teleport_client = self.create_client(TeleportAbsolute,'/turtle1/teleport_absolute')
        self.pen_client = self.create_client(SetPen,'/turtle1/set_pen')

        #BEGIN_CITAION [1]
        self.declare_parameter('frequency', 100)
        self._freq = self.get_parameter('frequency').value #--ros-args -p frequency:=100.0
        self.pure_cmd_vel_pub = self.create_publisher(Twist, 'pure_cmd_vel', 10)
        self._tmr = self.create_timer(1/self._freq, self.timer_callback) # T=1/f
        #END_CITAION [1]

    #BEGIN_CITATION[11]
    def teleport(self, x, y, theta):
        request = TeleportAbsolute.Request()
        request.x, request.y, request.theta = x, y, theta
        self.teleport_client.call_async(request)
    #END_CITATION[11]

    def turtle_pose_callback(self,pose_msg):
        self.current_x = pose_msg.x
        self.current_y = pose_msg.y
        self.current_theta = pose_msg.theta
        self.get_logger().info(f'x=msg{pose_msg.x},y=msg{pose_msg.y},theta=msg{pose_msg.theta}')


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

    def load_callback(self, request, response):
        total_distance = 0.0
        waypoints = request.waypoints
        self.moving = False #loading new waypoints should put turtle in stopped state

        self.waypoints = waypoints #store waypoints we are given
        self.current_waypoint = 0
        first = self.waypoints[0]
        self.teleport(first.x, first.y,0.0)

        for i in range(len(waypoints)-1): #minus 1 to avoid next point crashing program
            current_point = np.array([waypoints[i].x, waypoints[i].y])
            next_point = np.array([waypoints[i+1].x, waypoints[i+1].y])
            diff = next_point - current_point
            distance_calculation = np.linalg.norm(diff)
            total_distance = total_distance + distance_calculation

        first_point = np.array([waypoints[0].x, waypoints[0].y])
        last_point = np.array([waypoints[-1].x, waypoints[-1].y])
        final_diff = first_point-last_point
        back_to_origin_distance = np.linalg.norm(final_diff)
        total_distance = total_distance + back_to_origin_distance
        
        response.distance = total_distance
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