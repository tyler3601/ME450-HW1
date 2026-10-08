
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
import math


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
        self.current_waypoint_index = 0
        self.current_triangle_index = 0
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_theta = 0.0
        #ros2 service call /toggle std_srvs/srv/Empty "{}"
        self.toggle_srv = self.create_service(Empty, 'toggle', self.toggle_callback) #type, name, and callback
        self.load_srv = self.create_service(LoadWaypoints, 'load', self.load_callback) #type, name, and callback

        self.turtle_pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.turtle_pose_callback,10) #get pose from turtlesim

        self.teleport_client = self.create_client(TeleportAbsolute,'/turtle1/teleport_absolute')
        self.pen_client = self.create_client(SetPen,'/turtle1/set_pen')
        self.reset_client = self.create_client(Empty,'/reset')

        #BEGIN_CITAION [1]
        self.declare_parameter('frequency', 100)
        self._freq = self.get_parameter('frequency').value #--ros-args -p frequency:=100.0
        self.pure_cmd_vel_pub = self.create_publisher(Twist, '/turtle1/pure_cmd_vel', 10)
        self._tmr = self.create_timer(1/self._freq, self.timer_callback) # T=1/f
        #END_CITAION [1]
        self.declare_parameter('tolerance', .05)
        self.tolerance = self.get_parameter('tolerance').value 

    #BEGIN_CITATION[11]
    def teleport(self, x, y, theta):
        request = TeleportAbsolute.Request()
        request.x = x
        request.y = y
        request.theta = theta
        tele_service_call = self.teleport_client.call_async(request)
        return tele_service_call

    def reset(self):
        request = Empty.Request()
        self.reset_client.call_async(request)

    #BEGIN_CITATION[12]
    def pen_up(self):
        request = SetPen.Request()
        request.r = 255
        request.b = 255
        request.g = 255
        request.width = 3
        request.off = 1

        pen_service_call = self.pen_client.call_async(request)
        return pen_service_call

    def pen_down(self):
        request = SetPen.Request()
        request.r = 255
        request.b = 255
        request.g = 255
        request.width = 3
        request.off = 0
    
        pen_service_call = self.pen_client.call_async(request)
        return pen_service_call
    #END_CITATION[12]

    #using chaining of async service calls 
    def render_triangle(self, triangle): 
        #store trinagle vertices in node
        self.triangle = triangle

        #BEGIN_CITATION [13]
        #start service call and when it finishes run next function
        future = self.pen_up()
        future.add_done_callback(self.go_to_triangle_top)
        #END_CITATION [13]
    
    def go_to_triangle_top(self,future):
        top = self.triangle[0]

        future = self.teleport(top[0],top[1], 0.0)

        future.add_done_callback(self.start_drawing)

    def start_drawing(self,future):
        future = self.pen_down()
        future.add_done_callback(self.draw_edge_one)

    def draw_edge_one(self,future):
        side1 = self.triangle[1]
        future = self.teleport(side1[0],side1[1], 0.0)
        future.add_done_callback(self.draw_edge_two)

    def draw_edge_two(self,future):
        side2 = self.triangle[2]
        future = self.teleport(side2[0],side2[1], 0.0)
        future.add_done_callback(self.draw_edge_three)

    def draw_edge_three(self,future):
        side3 = self.triangle[0] #top of trinagle
        future = self.teleport(side3[0],side3[1], 0.0)
        future.add_done_callback(self.finish)

    def finish(self,future):
        pen_future = self.pen_up()
        pen_future.add_done_callback(self.triangle_finish)

    def triangle_finish(self,future):
        self.current_triangle_index+=1
        if self.current_triangle_index < len((self.waypoints)):
            self.draw_next_triangle()

    def draw_next_triangle(self):
        current = self.waypoints[self.current_triangle_index]

        #BEGIN_CITATION [13]
        next_index = (self.current_triangle_index + 1 ) % len(self.waypoints)
        #END_CITATION [13]


        next_wp = self.waypoints[next_index]

        diff_x = next_wp.x - current.x
        diff_y = next_wp.y - current.y

        direction_to_waypoint = math.atan2(diff_y,diff_x)

        #now call out helper function
        triangle = self.triangle_maker(current.x,current.y,direction_to_waypoint, 1.0, 1.5)
        self.render_triangle(triangle)

    def triangle_maker(self,cx,cy,direction, width, height):
        #
        ax, bx = 2 * height / 3, -height / 3 #ax-> x coord of triangle apex, bx-> x coord of triangle base
        my_triangle = [(ax, 0), (bx, width / 2), (bx, -width / 2)] #create vertices
        c, s = math.cos(direction), math.sin(direction) #for 2D rotation matrix formula
        my_points= [] #list of our points

        #rotate
        for x,y in my_triangle:
            rotated_x = x * c - y * s
            rotated_y = x * s + y * c

            #now translate to be in frame of turtlesim (use cx,cy)
            actual_x = cx+rotated_x
            actual_y = cy+rotated_y
            my_points.append((actual_x,actual_y))

        return my_points
    #END_CITATION[11]

    def turtle_pose_callback(self,pose_msg):
        self.current_x = pose_msg.x
        self.current_y = pose_msg.y
        self.current_theta = pose_msg.theta
        #self.get_logger().info(f'x={pose_msg.x},y={pose_msg.y},theta={pose_msg.theta}')


    #BEGIN_CITATION [3]
    def timer_callback(self):
        if self.moving == True:
    #BEGIN_CITATION [3]
            target = self.waypoints[self.current_waypoint_index]
            diff_x = target.x - self.current_x
            diff_y = target.y - self.current_y

            dist = math.sqrt(diff_x**2 + diff_y**2)
            self.get_logger().debug(f'Target={self.current_waypoint_index}, distance = {dist}')
            if dist < self.tolerance:
                self.current_waypoint_index +=1
                #make sure we go back to o from last waypoint
                if self.current_waypoint_index >= len(self.waypoints):
                    self.current_waypoint_index =0
                return

            #what angle should turtle face
            angle = math.atan2(diff_y,diff_x)
            angle_error = angle - self.current_theta
            #create message

            vel_msg = Twist()
            vel_msg.linear.x = 1.0
            gain = 2.0
            vel_msg.angular.z = gain * angle_error
            self.pure_cmd_vel_pub.publish(vel_msg)
            self.get_logger().debug('sending command')

    def toggle_callback(self, request, response):
        if self.moving == False:
            if len(self.waypoints) == 0:
                self.get_logger().error('no waypoints loaded')
                return response
            self.moving = True
            self.get_logger().info('Toggle switched to True')
        else: 
            self.moving = False
            self.get_logger().info('Stopping')

        return response

    def load_callback(self, request, response):
        #self.reset()
        total_distance = 0.0
        waypoints = request.waypoints
        self.moving = False #loading new waypoints should put turtle in stopped state

        self.waypoints = waypoints #store waypoints we are given
        self.current_waypoint_index = 0

        current = self.waypoints[0]
        next_wp = self.waypoints[1]

        diff_x = next_wp.x - self.current_x
        diff_y = next_wp.y - self.current_y

        direction_to_waypoint = math.atan2(diff_y,diff_x)

        #now call out helper function
        triangle = self.triangle_maker(current.x,current.y,direction_to_waypoint, 1.0, 1.5)
        self.get_logger().info(f'Triangle vertices {triangle}')
        self.render_triangle(triangle)
        
        first = self.waypoints[0]
        self.teleport(first.x, first.y,direction_to_waypoint) #move turtle to that first waypoint
        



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