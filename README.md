# ME450 Embedded Systems Homework 1
Author: Tyler Moran

## Overview
A waypoint following project for ROS 2

## Instructions
1. Use `ros2 launch ${pkg} ${launchfile}` to run the code
2. The `ros2 service call /load turtle_interfaces/srv/LoadWaypoints "{waypoints: [
{x: 3.8, y: 5.5, z: 0.0},
{x: 1.4, y: 1.5, z: 0.0},
{x: 2.3, y: 9.4, z: 0.0},
{x: 7.1, y: 6.1, z: 0.0},
{x: 4.0, y: 2.7, z: 0.0},
{x: 8.1, y: 1.5, z: 0.0}
]}"
` service loads waypoints for the turtle to follow
3. The `ros2 service call /toggle std_srvs/srv/Empty "{}"
` starts and stops the turtle.

## Tasks asks I still need to finish:
1) Plot centroid of triangle
2) Publish Error Metrics
3) Create proper launch.xml file
4) Capture final Screencast and ros2bag
