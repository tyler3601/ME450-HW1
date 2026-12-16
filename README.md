# ROS 2 Waypoint Following in Turtlesim

**Tyler Moran** · Northwestern University · ME 450 Embedded Systems in Robotics

A Python controller steers a simulated turtle around a closed route. Each triangle marks a waypoint and points toward the next one. A second ROS 2 node adds noise to the velocity commands so you can see how the controller corrects its course using pose feedback.

## Demo

https://github.com/user-attachments/assets/10bec433-86bb-42b2-9b6a-8f5bb8bba3f3


## How it works

- The `/load` service accepts a list of points, draws the waypoint markers, and returns the route distance.
- The `waypoint` node reads `/turtle1/pose` and publishes velocity commands on `/turtle1/pure_cmd_vel`.
- The `corrupt` node adds noise and forwards the commands to `/turtle1/cmd_vel`.
- The controller switches targets within 0.05 units of a waypoint and loops back to the first point after the last.

## Build

Install ROS 2 with Turtlesim, `turtlesim_msgs`, NumPy, and colcon. Place this repository under your workspace's `src/` directory. From the workspace root, with ROS 2 sourced, run:

```bash
colcon build --symlink-install --packages-select turtle_interfaces turtlecon
source install/setup.bash
```

## Run the demo

Open four terminals in the workspace root. Source ROS 2 and run `source install/setup.bash` in each terminal.

Run one command per terminal in the first three terminals:

```bash
ros2 run turtlesim turtlesim_node
ros2 run turtlecon corrupt
ros2 run turtlecon waypoint
```

In the fourth terminal, load the six waypoints shown in the demo:

```bash
ros2 service call /load turtle_interfaces/srv/LoadWaypoints "{waypoints: [
  {x: 3.8, y: 5.5, z: 0.0},
  {x: 1.4, y: 1.5, z: 0.0},
  {x: 2.3, y: 9.4, z: 0.0},
  {x: 7.1, y: 6.1, z: 0.0},
  {x: 4.0, y: 2.7, z: 0.0},
  {x: 8.1, y: 1.5, z: 0.0}
]}"
```

Wait for the distance response, then start the turtle. Repeat this command to pause or resume:

```bash
ros2 service call /toggle std_srvs/srv/Empty "{}"
```
