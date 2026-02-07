---
sidebar_position: 2
title: "Week 2: Sensors and Actuators"
---

# Sensors and Actuators for Physical AI

A robot without sensors is blind; a robot without actuators is paralyzed. This chapter covers the fundamental hardware components that allow a Physical AI system to perceive its environment and act upon it. We will examine the major sensor modalities, the actuator technologies that drive robot motion, and the concept of sensor fusion that ties perception together.

## Sensor Systems

### LIDAR (Light Detection and Ranging)

LIDAR sensors emit laser pulses and measure the time it takes for each pulse to return after reflecting off surfaces. The result is a **point cloud** -- a three-dimensional collection of points representing the geometry of the environment.

- **2D LIDAR** (e.g., RPLIDAR A1) sweeps a single laser in a plane, producing a 360-degree distance scan. Common in mobile robot navigation.
- **3D LIDAR** (e.g., Velodyne VLP-16, Ouster OS1) uses multiple laser channels to produce volumetric point clouds. Essential for outdoor autonomous navigation.

Key parameters: range (how far it can see), angular resolution (how finely it samples angles), update rate (scans per second), and number of channels (for 3D LIDAR).

### Cameras

Cameras are the most information-dense sensors available to robots:

- **RGB cameras** provide color images. Paired with deep learning models, they enable object detection, semantic segmentation, and visual servoing.
- **Depth cameras** (e.g., Intel RealSense D435i, Microsoft Azure Kinect) produce per-pixel distance measurements using structured light or time-of-flight principles.
- **Stereo cameras** use two offset lenses (mimicking human binocular vision) to compute depth through triangulation.

The Intel **RealSense D435i** is a workhorse in robotics research. It combines an RGB sensor, an infrared stereo depth sensor, and an onboard IMU in a single compact module. It streams depth-aligned color images at up to 90 fps.

```python
# Reading frames from an Intel RealSense D435i using pyrealsense2
import pyrealsense2 as rs
import numpy as np

# Configure the pipeline
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

# Start streaming
pipeline.start(config)

try:
    while True:
        frames = pipeline.wait_for_frames()
        depth_frame = frames.get_depth_frame()
        color_frame = frames.get_color_frame()

        if not depth_frame or not color_frame:
            continue

        # Convert to numpy arrays
        depth_image = np.asanyarray(depth_frame.get_data())
        color_image = np.asanyarray(color_frame.get_data())

        # Depth at the center pixel (in meters)
        center_x, center_y = 320, 240
        distance = depth_frame.get_distance(center_x, center_y)
        print(f"Center pixel depth: {distance:.3f} m")
finally:
    pipeline.stop()
```

### IMU (Inertial Measurement Unit)

An IMU combines three sensor types:

- **Accelerometer** -- measures linear acceleration along three axes. Tells the robot how it is accelerating (including the constant pull of gravity).
- **Gyroscope** -- measures angular velocity around three axes. Tells the robot how fast it is rotating.
- **Magnetometer** -- measures the local magnetic field. Provides an absolute heading reference (like a compass).

IMUs are critical for balance control in humanoid robots. A bipedal robot standing on two feet must detect tiny deviations from vertical and correct them within milliseconds.

### Force/Torque Sensors

Mounted at joints or end-effectors (robot hands), force/torque sensors measure the forces and moments applied to or by the robot. A six-axis F/T sensor reports three force components (Fx, Fy, Fz) and three torque components (Tx, Ty, Tz). These sensors enable:

- **Compliant manipulation** -- the robot can feel how hard it is gripping an object and adjust.
- **Contact detection** -- knowing when a foot has touched the ground is essential for walking.
- **Safety** -- if unexpected forces are detected (a collision with a person), the robot can halt immediately.

## Actuator Technologies

### Electric Motors (Servos and BLDC)

The dominant actuator in modern humanoid robotics. **Brushless DC (BLDC) motors** paired with gearboxes or harmonic drives provide high torque in compact packages. **Servo motors** integrate a motor, encoder, and controller into a single unit.

Advantages: efficient, clean, precise, easy to control electronically.
Disadvantages: torque density is lower than hydraulics; gearboxes introduce backlash.

### Hydraulic Actuators

Used in the original Boston Dynamics Atlas. Hydraulic cylinders provide exceptional force and power density. However, they require a hydraulic pump, hoses, and fluid -- adding weight, complexity, and maintenance burden. The industry trend is moving away from hydraulics toward electric actuation.

### Quasi-Direct Drive Actuators

A recent innovation that uses high-torque BLDC motors with very low gear ratios (or no gearbox at all). This produces **backdrivable** actuators -- meaning the robot's joints can be pushed by external forces, which is critical for safe human-robot interaction and for learning contact-rich tasks.

## Sensor Fusion

No single sensor gives a complete picture of the world. **Sensor fusion** is the process of combining data from multiple sensors to produce a more accurate and robust estimate of the robot's state and environment.

A common example is fusing IMU data with visual odometry:

```python
# Simplified complementary filter for IMU + visual odometry fusion
import numpy as np

class ComplementaryFilter:
    """Fuses gyroscope (fast, drifts) with visual odometry (slow, stable)."""

    def __init__(self, alpha=0.98):
        self.alpha = alpha  # Weight for gyroscope (high-frequency trust)
        self.angle = 0.0

    def update(self, gyro_rate, visual_angle, dt):
        """
        gyro_rate: angular velocity from gyroscope (rad/s)
        visual_angle: absolute angle estimate from vision (rad)
        dt: time step (seconds)
        """
        # Gyro integration (fast but drifts over time)
        gyro_estimate = self.angle + gyro_rate * dt

        # Blend: trust gyro for short-term, vision for long-term
        self.angle = self.alpha * gyro_estimate + (1 - self.alpha) * visual_angle
        return self.angle
```

More sophisticated approaches use **Extended Kalman Filters (EKF)** or **factor graphs** to fuse LIDAR, cameras, IMUs, wheel odometry, and GPS into a unified state estimate. ROS 2 provides the `robot_localization` package, which implements EKF-based fusion out of the box.

## The Sensor Data Pipeline

In a ROS 2-based system, sensor data flows through a well-defined pipeline:

1. **Driver node** reads raw data from hardware (e.g., the RealSense ROS 2 wrapper).
2. **Preprocessing node** filters noise, downsamples point clouds, or rectifies images.
3. **Perception node** runs inference -- object detection, SLAM, pose estimation.
4. **Fusion node** combines multiple perception outputs into a world model.
5. **Planning/control nodes** consume the fused world model to decide actions.

Understanding this pipeline is essential before we dive into ROS 2 in the next chapter, where we will learn how to build the software infrastructure that connects these components.
