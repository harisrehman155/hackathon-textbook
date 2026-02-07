---
sidebar_position: 2
title: "Week 7: URDF and Sensor Simulation"
---

# URDF and Sensor Simulation

**Every simulated robot begins as an XML file that defines what it is made of and how it moves.**

In the previous chapter you built a Gazebo world with static geometry. Now it is time to populate that world with an articulated robot. The **Unified Robot Description Format (URDF)** is the standard way to describe a robot's kinematic chain, visual appearance, collision geometry, and physical properties within the ROS 2 ecosystem. This chapter walks through URDF construction, joint types, sensor plugins, and visualization with RViz2.

## Anatomy of a URDF

A URDF file is an XML document organized around two core elements:

- **Links** -- the rigid bodies of the robot (torso, upper arm, forearm, hand, etc.). Each link can have visual geometry (what you see), collision geometry (what the physics engine uses), and inertial properties (mass and rotational inertia).
- **Joints** -- the connections between links that define how they move relative to each other. A joint specifies a parent link, a child link, an axis of motion, and position or effort limits.

Together, links and joints form a **kinematic tree** rooted at a single `base_link`. URDF does not support closed kinematic chains (loops), though Gazebo's SDF format does.

## Joint Types

URDF supports several joint types, each suited to different mechanical configurations:

| Joint Type | Motion | Typical Use |
|------------|--------|-------------|
| **revolute** | Rotation about an axis, bounded by upper and lower limits | Elbow, knee, finger knuckle |
| **continuous** | Unlimited rotation about an axis | Wheels, rotating wrists |
| **prismatic** | Linear translation along an axis, bounded by limits | Telescoping limbs, linear actuators |
| **fixed** | No motion; rigidly attaches child to parent | Sensor mounts, structural brackets |

For a humanoid robot, the vast majority of joints are **revolute** -- the hip, knee, ankle, shoulder, elbow, and neck joints all rotate within defined ranges, just like their biological counterparts.

## Building a Robot Arm in URDF

The following URDF defines a minimal two-link robot arm with a revolute shoulder joint and a revolute elbow joint. This is a simplified fragment of what a full humanoid arm description would contain.

```xml
<?xml version="1.0"?>
<robot name="simple_arm" xmlns:xacro="http://www.ros.org/wiki/xacro">

  <!-- Base link (fixed to the world or torso) -->
  <link name="base_link">
    <visual>
      <geometry><cylinder radius="0.05" length="0.02"/></geometry>
      <material name="grey"><color rgba="0.5 0.5 0.5 1"/></material>
    </visual>
  </link>

  <!-- Upper arm -->
  <link name="upper_arm">
    <visual>
      <origin xyz="0 0 0.15" rpy="0 0 0"/>
      <geometry><cylinder radius="0.03" length="0.3"/></geometry>
      <material name="blue"><color rgba="0.2 0.4 0.9 1"/></material>
    </visual>
    <collision>
      <origin xyz="0 0 0.15" rpy="0 0 0"/>
      <geometry><cylinder radius="0.03" length="0.3"/></geometry>
    </collision>
    <inertial>
      <mass value="1.2"/>
      <origin xyz="0 0 0.15" rpy="0 0 0"/>
      <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.001"/>
    </inertial>
  </link>

  <!-- Shoulder joint -->
  <joint name="shoulder_joint" type="revolute">
    <parent link="base_link"/>
    <child link="upper_arm"/>
    <origin xyz="0 0 0.01" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="-1.57" upper="1.57" effort="50.0" velocity="2.0"/>
  </joint>

  <!-- Forearm -->
  <link name="forearm">
    <visual>
      <origin xyz="0 0 0.125" rpy="0 0 0"/>
      <geometry><cylinder radius="0.025" length="0.25"/></geometry>
      <material name="light_blue"><color rgba="0.4 0.7 1.0 1"/></material>
    </visual>
    <collision>
      <origin xyz="0 0 0.125" rpy="0 0 0"/>
      <geometry><cylinder radius="0.025" length="0.25"/></geometry>
    </collision>
    <inertial>
      <mass value="0.8"/>
      <origin xyz="0 0 0.125" rpy="0 0 0"/>
      <inertia ixx="0.005" ixy="0" ixz="0" iyy="0.005" iyz="0" izz="0.0005"/>
    </inertial>
  </link>

  <!-- Elbow joint -->
  <joint name="elbow_joint" type="revolute">
    <parent link="upper_arm"/>
    <child link="forearm"/>
    <origin xyz="0 0 0.3" rpy="0 0 0"/>
    <axis xyz="1 0 0"/>
    <limit lower="0" upper="2.35" effort="30.0" velocity="2.0"/>
  </joint>

</robot>
```

Several details deserve attention:

- Each link's **`<inertial>`** block is mandatory for physics simulation. Gazebo will treat links without inertia as massless, which produces unpredictable dynamics.
- The **`<collision>`** geometry can differ from the **`<visual>`** geometry. A common pattern is to use simplified shapes (boxes, cylinders) for collision to speed up the physics engine while using detailed meshes for rendering.
- Joint **limits** encode the mechanical range of motion (`lower`, `upper` in radians), the maximum torque (`effort` in Nm), and the maximum angular velocity (`velocity` in rad/s). The controller must respect these limits, and Gazebo will enforce them during simulation.

## Spawning the Robot in Gazebo

Use the ROS 2 launch system to load the URDF and spawn it into a running Gazebo world:

```bash
# Publish the robot description to the /robot_description topic
ros2 run robot_state_publisher robot_state_publisher --ros-args \
    -p robot_description:="$(xacro simple_arm.urdf.xacro)"

# Spawn the robot entity in Gazebo
ros2 run ros_gz_sim create -name simple_arm -topic robot_description
```

The `robot_state_publisher` reads the URDF tree and broadcasts TF transforms for every joint, which is essential for any downstream node that needs to know where each link is in space.

## Simulating Sensors with Gazebo Plugins

A robot without sensors is blind. Gazebo provides a plugin system that attaches virtual sensors to URDF links and publishes their data over ROS 2 topics. Below are configurations for three of the most important sensor types in humanoid robotics.

### LiDAR Sensor

LiDAR provides a 360-degree distance scan of the environment and is essential for obstacle avoidance and mapping.

```xml
<gazebo reference="head_link">
  <sensor name="lidar" type="gpu_lidar">
    <topic>/scan</topic>
    <update_rate>10</update_rate>
    <lidar>
      <scan>
        <horizontal>
          <samples>640</samples>
          <min_angle>-3.14159</min_angle>
          <max_angle>3.14159</max_angle>
        </horizontal>
      </scan>
      <range>
        <min>0.1</min>
        <max>30.0</max>
      </range>
    </lidar>
  </sensor>
</gazebo>
```

### Depth Camera

A depth camera (like an Intel RealSense or Azure Kinect) produces both RGB images and per-pixel depth maps. This combination powers visual perception, object detection, and 3D reconstruction.

```xml
<gazebo reference="head_link">
  <sensor name="depth_camera" type="depth_camera">
    <topic>/camera/depth</topic>
    <update_rate>30</update_rate>
    <camera>
      <horizontal_fov>1.047</horizontal_fov>
      <image>
        <width>640</width>
        <height>480</height>
        <format>R_FLOAT32</format>
      </image>
      <clip>
        <near>0.1</near>
        <far>10.0</far>
      </clip>
    </camera>
  </sensor>
</gazebo>
```

### IMU (Inertial Measurement Unit)

An IMU measures linear acceleration and angular velocity. It is critical for balance control in bipedal robots -- the IMU tells the controller how the robot's torso is tilting so corrective torques can be applied in real time.

```xml
<gazebo reference="torso_link">
  <sensor name="imu_sensor" type="imu">
    <topic>/imu/data</topic>
    <update_rate>200</update_rate>
    <imu>
      <angular_velocity>
        <x><noise type="gaussian"><mean>0</mean><stddev>0.0002</stddev></noise></x>
        <y><noise type="gaussian"><mean>0</mean><stddev>0.0002</stddev></noise></y>
        <z><noise type="gaussian"><mean>0</mean><stddev>0.0002</stddev></noise></z>
      </angular_velocity>
      <linear_acceleration>
        <x><noise type="gaussian"><mean>0</mean><stddev>0.017</stddev></noise></x>
        <y><noise type="gaussian"><mean>0</mean><stddev>0.017</stddev></noise></y>
        <z><noise type="gaussian"><mean>0</mean><stddev>0.017</stddev></noise></z>
      </linear_acceleration>
    </imu>
  </sensor>
</gazebo>
```

Notice the **noise models** on the IMU. Real sensors are never perfect, and training a controller on noise-free simulation data leads to policies that fail on real hardware. Adding Gaussian noise in simulation is a simple but effective form of **domain randomization** that improves sim-to-real transfer.

## Sensor Data in ROS 2

Once the Gazebo-ROS bridge is running, sensor data appears as standard ROS 2 topics:

```bash
# List all active topics
ros2 topic list

# Inspect IMU messages
ros2 topic echo /imu/data

# Check the LiDAR scan rate
ros2 topic hz /scan
```

The message types follow ROS 2 conventions: `sensor_msgs/msg/LaserScan` for LiDAR, `sensor_msgs/msg/Image` and `sensor_msgs/msg/CameraInfo` for cameras, and `sensor_msgs/msg/Imu` for the inertial unit. Any ROS 2 node you write can subscribe to these topics identically whether the data comes from simulation or real hardware -- this is the principle of **hardware abstraction** that makes ROS 2 so powerful.

## Visualizing with RViz2

RViz2 is the standard ROS 2 visualization tool. It renders the robot model, TF frames, sensor data, and navigation maps in a 3D viewport.

```bash
# Launch RViz2 with a default configuration
rviz2
```

Inside RViz2, add the following display types to inspect your robot:

1. **RobotModel** -- renders the URDF visual meshes using the `/robot_description` topic and TF transforms.
2. **TF** -- shows the coordinate frames for every link and joint.
3. **LaserScan** -- visualizes LiDAR data from `/scan` as colored points.
4. **PointCloud2** -- displays depth camera output as a 3D point cloud.

RViz2 is not a simulator -- it does not compute physics. It is a diagnostic window into your robot's state and perception. During development, you will typically run Gazebo and RViz2 side by side: Gazebo simulates the world, and RViz2 shows you what the robot perceives.

## Summary

In this chapter you learned how to describe a robot's mechanical structure using URDF, how joint types map to real-world mechanisms, how to attach simulated sensors through Gazebo plugins, and how to visualize everything in RViz2. With a simulated robot that can see and feel its environment, you are now ready to move into Module 3, where NVIDIA Isaac brings GPU-accelerated perception, photorealistic rendering, and reinforcement learning to the simulation pipeline.
