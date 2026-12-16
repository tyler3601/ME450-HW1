# ROS 2 Waypoint Navigation

**Tyler Moran | Northwestern University | ME 450 Embedded Systems in Robotics**

## Overview

Developed a ROS 2 waypoint-following controller in Python that
autonomously navigates a simulated turtle through a sequence of
user-defined waypoints.

The system uses closed-loop position feedback to continuously
adjust the turtle's heading while a separate node introduces
Gaussian noise into velocity commands to simulate motion
uncertainty.

Each waypoint is represented by a triangle oriented toward the
next waypoint in the sequence.

## Demonstration

https://github.com/user-attachments/assets/8c0519fc-687a-4ad8-98bc-cad061a34fbf

## Technical Features

- Closed-loop waypoint navigation
- Proportional heading control
- Gaussian velocity noise injection
- Custom ROS 2 service interfaces
- Asynchronous service clients
- Automated demonstration initialization
- Configurable ROS 2 parameters
- Cyclic waypoint traversal

## System Architecture

| Node | Function |
|------|----------|
| `turtlesim_node` | Simulates robot motion and publishes pose feedback |
| `waypoint` | Computes velocity commands from waypoint and pose information |
| `corrupt` | Introduces Gaussian noise into velocity commands |
| `start_demo` | Automatically loads waypoints and initiates motion |

## Installation

Clone the repository into a ROS 2 workspace:

```bash
mkdir -p ~/waypoint_ws/src
cd ~/waypoint_ws/src
git clone https://github.com/tyler3601/ROS2-Waypoint-Navigation.git
```

Build and source the workspace:

```bash
cd ~/waypoint_ws
colcon build --symlink-install
source install/setup.bash
```

## Running the Demonstration

Launch the complete system:

```bash
ros2 launch turtlecon waypoints.launch.xml
```

The launch file automatically starts Turtlesim, initializes
the controller, loads six waypoints, and begins navigation.

## Pause and Resume

```bash
ros2 service call /toggle std_srvs/srv/Empty "{}"
```

## Manual Mode

To launch the system without automatically loading waypoints:

```bash
ros2 launch turtlecon waypoints.launch.xml autostart:=false
```

Load a custom waypoint sequence:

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

Begin navigation using the toggle service.

## Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `frequency` | 100 Hz | Controller update frequency |
| `tolerance` | 0.04 | Waypoint acceptance distance |
| `noise` | 0.04 | Velocity noise coefficient |

## Technologies

- ROS 2
- Python
- NumPy
- Turtlesim
- XML Launch Files
- YAML
