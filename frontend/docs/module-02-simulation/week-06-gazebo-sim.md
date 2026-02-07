---
sidebar_position: 1
title: "Week 6: Robot Simulation with Gazebo"
---

# Robot Simulation with Gazebo

**Why break a $50,000 robot when you can break a virtual one for free?**

Simulation is the cornerstone of modern robotics development. Before a single motor turns on physical hardware, engineers validate control algorithms, sensor configurations, and safety behaviors in simulated environments. This chapter introduces Gazebo, the most widely adopted open-source robotics simulator, and shows you how to integrate it with ROS 2 for a complete development workflow.

## Why Simulation Matters

Developing directly on physical robots introduces three critical problems:

- **Safety** -- An untested control algorithm could send a humanoid robot toppling over, damaging expensive hardware or injuring nearby people. Simulation provides a risk-free sandbox.
- **Cost** -- Physical testing requires hardware availability, lab space, and human supervision. Simulation runs on a single workstation and can execute thousands of test episodes overnight.
- **Speed** -- Resetting a physical experiment takes minutes. Resetting a simulation takes milliseconds. This acceleration is especially powerful for reinforcement learning, where an agent may need millions of trials to converge on a policy.

The concept of a **digital twin** -- a physics-accurate virtual replica of a real robot and its environment -- has become standard practice across the industry, from warehouse logistics to humanoid locomotion research.

## Gazebo: Architecture and History

Gazebo was originally developed at the University of Southern California in 2004 and has been maintained by Open Robotics alongside ROS. The modern version, **Gazebo Sim** (formerly Ignition Gazebo), is a complete rewrite with a modular architecture built around an Entity Component System (ECS).

The key architectural components are:

| Component | Role |
|-----------|------|
| **Physics Engine** | Computes rigid body dynamics, collisions, and constraints |
| **Rendering Engine** | Produces camera images, depth maps, and LiDAR point clouds |
| **Sensor System** | Simulates IMUs, GPS, force-torque sensors, and more |
| **Transport Layer** | Passes messages between Gazebo and external programs (including ROS 2) |

Gazebo supports multiple physics engine backends. **ODE** (Open Dynamics Engine) is the default and handles most use cases well. **Bullet** is favored for its soft-body dynamics. **DART** (Dynamic Animation and Robotics Toolkit) is popular in research for its accurate contact modeling and analytical Jacobian computation. You can switch engines without changing your robot or world descriptions.

## Setting Up Gazebo with ROS 2

Assuming you have ROS 2 Humble installed on Ubuntu 22.04, install Gazebo and the ROS integration bridge:

```bash
# Install Gazebo Harmonic (LTS release)
sudo apt-get update
sudo apt-get install ros-humble-ros-gz

# Verify the installation
gz sim --version
```

The `ros-humble-ros-gz` metapackage installs Gazebo itself, the `ros_gz_bridge` for topic bridging, and `ros_gz_sim` for launch file integration.

## Creating a Simulation World with SDF

Gazebo worlds are described using the **Simulation Description Format (SDF)**, an XML schema that defines the environment geometry, physics properties, lighting, and plugins. Below is a minimal world file that creates a ground plane, a light source, and a simple box object:

```xml
<?xml version="1.0" ?>
<sdf version="1.8">
  <world name="simple_world">

    <!-- Physics configuration -->
    <physics name="1ms" type="ode">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>

    <!-- Sunlight -->
    <light type="directional" name="sun">
      <cast_shadows>true</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.8 0.8 0.8 1</diffuse>
      <direction>-0.5 0.1 -0.9</direction>
    </light>

    <!-- Ground plane -->
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><plane><normal>0 0 1</normal></plane></geometry>
        </collision>
        <visual name="visual">
          <geometry><plane><normal>0 0 1</normal><size>100 100</size></plane></geometry>
          <material>
            <ambient>0.8 0.8 0.8 1</ambient>
          </material>
        </visual>
      </link>
    </model>

    <!-- A box that will fall under gravity -->
    <model name="box">
      <pose>0 0 2.0 0 0 0</pose>
      <link name="box_link">
        <inertial>
          <mass>1.0</mass>
          <inertia>
            <ixx>0.167</ixx><iyy>0.167</iyy><izz>0.167</izz>
          </inertia>
        </inertial>
        <collision name="collision">
          <geometry><box><size>1 1 1</size></box></geometry>
          <surface>
            <friction>
              <ode><mu>0.6</mu><mu2>0.6</mu2></ode>
            </friction>
          </surface>
        </collision>
        <visual name="visual">
          <geometry><box><size>1 1 1</size></box></geometry>
          <material>
            <ambient>0.2 0.6 0.9 1</ambient>
          </material>
        </visual>
      </link>
    </model>

  </world>
</sdf>
```

Save this file as `simple_world.sdf`. Several details are worth noting:

- **`max_step_size`** controls the physics time step. A 1 ms step provides stable simulation for most robots, though humanoid contact dynamics sometimes require 0.5 ms or smaller.
- **`real_time_factor`** of 1.0 means the simulation runs at wall-clock speed. Set it higher for accelerated training or lower for debugging.
- The **`<inertial>`** block is essential for any non-static model. Without proper mass and inertia values, the physics engine will produce unstable or unrealistic behavior.
- **Friction coefficients** (`mu`, `mu2`) determine how objects grip surfaces -- critical for simulating foot-ground contact in bipedal walking.

## Launching Your First Simulation

Launch the world directly from the command line:

```bash
# Launch Gazebo with the custom world
gz sim simple_world.sdf
```

You should see the Gazebo GUI render the ground plane with a blue box hovering at 2 meters. Once the simulation starts, gravity pulls the box down until it collides with the ground and settles.

## ROS 2 Integration

The real power of Gazebo comes from connecting it to ROS 2. A ROS 2 launch file lets you start Gazebo, spawn a robot, and bridge topics in a single command:

```python
# launch/sim_launch.py
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    # Start Gazebo with the custom world
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': 'simple_world.sdf'}.items(),
    )

    # Bridge clock from Gazebo to ROS 2
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
        output='screen',
    )

    return LaunchDescription([gazebo, bridge])
```

Run the launch file with:

```bash
ros2 launch my_robot_sim sim_launch.py
```

The `parameter_bridge` node translates Gazebo's internal transport messages into ROS 2 topics. The clock bridge is especially important: it ensures all ROS 2 nodes use simulation time rather than wall-clock time, so replaying or accelerating simulations produces consistent behavior.

## Physics Simulation Fundamentals

Understanding the physics pipeline helps you debug unexpected simulation behavior:

1. **Collision detection** -- Gazebo checks all geometry pairs for overlap each time step.
2. **Contact resolution** -- The physics engine computes contact forces that prevent objects from passing through each other, applying friction and restitution (bounciness).
3. **Dynamics integration** -- Forces (gravity, contacts, actuators) are integrated forward by `max_step_size` seconds to update velocities and positions.

When a humanoid robot's foot strikes the ground, all three stages must work correctly. If the collision mesh is too coarse, the foot clips through the floor. If friction is too low, the robot slides. If the time step is too large, the solver fails to converge and the simulation explodes.

## Summary

In this chapter you learned why simulation is indispensable for robotics, how Gazebo's modular architecture supports multiple physics backends, and how to create and launch a basic SDF world with ROS 2 integration. In the next chapter, you will build a robot description using URDF and attach simulated sensors to perceive the virtual environment.
