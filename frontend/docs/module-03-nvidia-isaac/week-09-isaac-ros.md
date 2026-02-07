---
sidebar_position: 2
title: "Week 9: Isaac ROS and Navigation"
---

# Isaac ROS and Navigation

## Hardware-Accelerated ROS 2 Packages

**Isaac ROS** is a collection of GPU-accelerated ROS 2 packages developed by NVIDIA. Standard ROS 2 perception and navigation pipelines run on the CPU, which creates bottlenecks when processing high-resolution camera feeds, point clouds, or running deep learning inference. Isaac ROS shifts these workloads to the GPU using NVIDIA's CUDA, TensorRT, and VPI (Vision Programming Interface) libraries, achieving 10-100x speedups on compatible hardware.

Isaac ROS packages are designed as drop-in replacements for their CPU-based ROS 2 counterparts. They consume and produce standard ROS 2 message types, so they integrate seamlessly into existing robotic systems.

Key Isaac ROS packages include:

- **isaac_ros_visual_slam** -- GPU-accelerated Visual SLAM
- **isaac_ros_apriltag** -- GPU-accelerated fiducial detection
- **isaac_ros_dnn_inference** -- TensorRT-based neural network inference
- **isaac_ros_depth_segmentation** -- Depth-based scene segmentation
- **isaac_ros_nvblox** -- Real-time 3D reconstruction and costmap generation

## Visual SLAM (VSLAM)

**Visual Simultaneous Localization and Mapping** is the problem of estimating a robot's position (localization) while simultaneously building a map of the environment, using only camera images as input. For humanoid robots that operate in GPS-denied indoor environments, VSLAM is often the primary source of odometry.

### How VSLAM Works

The VSLAM pipeline proceeds through several stages:

1. **Feature Detection.** Distinctive keypoints (corners, edges, blobs) are detected in each camera frame using algorithms such as ORB, FAST, or learned feature extractors. These features must be robust to changes in viewpoint and lighting.

2. **Feature Matching.** Features from the current frame are matched to features in previous frames using descriptor similarity. When using a stereo camera, features are also matched between the left and right images to compute depth.

3. **Pose Estimation.** Given the matched 2D-to-3D correspondences, the camera's 6-DOF pose (position and orientation) is estimated using algorithms like PnP (Perspective-n-Point) with RANSAC for outlier rejection.

4. **Map Building.** Successfully triangulated 3D points are accumulated into a sparse point cloud map. Keyframes are selected at regular intervals to serve as reference frames for future matching.

5. **Loop Closure.** When the robot revisits a previously seen location, the system detects the loop and corrects accumulated drift using pose graph optimization.

NVIDIA's `isaac_ros_visual_slam` implements cuVSLAM, which runs the entire pipeline on the GPU, processing stereo or RGB-D frames at up to 120 FPS on a Jetson Orin.

### Running VSLAM with a Depth Camera

```bash
# Install Isaac ROS VSLAM (inside the Isaac ROS Docker container)
sudo apt install -y ros-humble-isaac-ros-visual-slam

# Launch VSLAM with a RealSense D435 depth camera
ros2 launch isaac_ros_visual_slam isaac_ros_visual_slam_realsense.launch.py
```

To integrate VSLAM with your own camera, configure the launch parameters:

```python
# custom_vslam_launch.py
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    vslam_node = Node(
        package='isaac_ros_visual_slam',
        executable='isaac_ros_visual_slam_node',
        name='visual_slam',
        parameters=[{
            'enable_slam_visualization': True,
            'enable_observations_view': True,
            'enable_landmarks_view': True,
            'denoise_input_images': True,
            'rectified_images': True,
            'base_frame': 'base_link',
            'camera_optical_frames': ['left_cam_optical', 'right_cam_optical'],
            'image_jitter_threshold_ms': 35.0,
        }],
        remappings=[
            ('visual_slam/image_0', '/camera/left/image_raw'),
            ('visual_slam/camera_info_0', '/camera/left/camera_info'),
            ('visual_slam/image_1', '/camera/right/image_raw'),
            ('visual_slam/camera_info_1', '/camera/right/camera_info'),
        ]
    )
    return LaunchDescription([vslam_node])
```

## Nav2: The Navigation 2 Stack

**Nav2** is the standard ROS 2 navigation framework. It provides a modular architecture for autonomous navigation: taking a robot from point A to point B while avoiding obstacles. Nav2 consists of several server components:

- **Planner Server** -- computes a global path from start to goal
- **Controller Server** -- generates velocity commands to follow the path
- **Behavior Server** -- executes recovery behaviors when the robot gets stuck
- **Costmap Server** -- maintains 2D occupancy grids representing obstacles

### Path Planning Algorithms for Bipedal Movement

Humanoid robots present unique navigation challenges compared to wheeled platforms. Their footprint changes with each step, they can step over small obstacles, and they must maintain balance while turning. Nav2 supports pluggable planning algorithms:

**A* (A-Star).** A graph search algorithm that uses a heuristic to find the shortest path efficiently. It guarantees optimality when the heuristic is admissible. Well-suited for static environments with known maps.

**D* Lite.** An incremental replanning algorithm that efficiently updates the optimal path when new obstacles are detected. Ideal for humanoid robots navigating dynamic environments with people and furniture.

**Dynamic Window Approach (DWA).** A local planning method that samples velocity commands in the robot's dynamic window (the set of velocities achievable given current velocity and acceleration limits) and selects the command that best progresses toward the goal while avoiding collisions. For bipedal robots, the velocity space must account for turning-in-place constraints and minimum step velocities.

### Nav2 Configuration for a Humanoid Robot

The following YAML configures Nav2's key parameters for a bipedal humanoid:

```yaml
# nav2_params.yaml
bt_navigator:
  ros__parameters:
    global_frame: map
    robot_base_frame: base_link
    odom_topic: /visual_slam/odom
    default_bt_xml_filename: "navigate_w_replanning_and_recovery.xml"
    plugin_lib_names:
      - nav2_compute_path_to_pose_action_bt_node
      - nav2_follow_path_action_bt_node
      - nav2_back_up_action_bt_node
      - nav2_wait_action_bt_node

controller_server:
  ros__parameters:
    controller_frequency: 20.0
    controller_plugins: ["FollowPath"]
    FollowPath:
      plugin: "dwb_core::DWBLocalPlanner"
      min_vel_x: 0.0          # Humanoids can stand still
      max_vel_x: 0.5          # Conservative walking speed (m/s)
      max_vel_theta: 0.8      # Maximum turning rate (rad/s)
      min_speed_xy: 0.05      # Minimum movement speed
      acc_lim_x: 0.3          # Walking acceleration limit
      decel_lim_x: -0.5       # Deceleration (stopping) limit
      acc_lim_theta: 1.0
      min_speed_theta: 0.1    # Avoid very slow turns (stability)
      critics: ["RotateToGoal", "Oscillation", "ObstacleFootprint",
                "GoalAlign", "PathAlign", "PathDist", "GoalDist"]

local_costmap:
  local_costmap:
    ros__parameters:
      update_frequency: 10.0
      publish_frequency: 5.0
      global_frame: odom
      robot_base_frame: base_link
      rolling_window: true
      width: 5
      height: 5
      resolution: 0.05
      robot_radius: 0.25       # Approximate footprint radius
      plugins: ["voxel_layer", "inflation_layer"]
      voxel_layer:
        plugin: "nav2_costmap_2d::VoxelLayer"
        enabled: true
        observation_sources: depth_camera
        depth_camera:
          topic: /camera/depth/points
          sensor_model: point_cloud
          clearing: true
          marking: true
          min_obstacle_height: 0.15  # Ignore ground irregularities
          max_obstacle_height: 2.0
      inflation_layer:
        plugin: "nav2_costmap_2d::InflationLayer"
        cost_scaling_factor: 3.0
        inflation_radius: 0.55

global_costmap:
  global_costmap:
    ros__parameters:
      update_frequency: 1.0
      publish_frequency: 0.5
      global_frame: map
      robot_base_frame: base_link
      resolution: 0.05
      track_unknown_space: true
      plugins: ["static_layer", "obstacle_layer", "inflation_layer"]
```

### Launching Nav2 with Isaac ROS

```bash
# Launch Nav2 with the humanoid-specific configuration
ros2 launch nav2_bringup navigation_launch.py \
  params_file:=/path/to/nav2_params.yaml \
  use_sim_time:=True

# In a separate terminal, launch Isaac ROS VSLAM for odometry
ros2 launch isaac_ros_visual_slam isaac_ros_visual_slam.launch.py

# Send a navigation goal via the command line
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose \
  "{pose: {header: {frame_id: 'map'}, pose: {position: {x: 3.0, y: 1.0, z: 0.0}, orientation: {w: 1.0}}}}"
```

## Costmaps and Obstacle Avoidance

Costmaps are the data structures that encode where a robot can and cannot travel. The **global costmap** covers the entire known map and is used for long-range path planning. The **local costmap** is a rolling window around the robot used for reactive obstacle avoidance.

For humanoid robots, costmap configuration deserves special attention. Unlike wheeled robots that cannot traverse any obstacle, a humanoid can potentially step over low obstacles (cables, thresholds) or navigate uneven terrain. The `min_obstacle_height` parameter in the voxel layer filters out ground-level features that a bipedal robot can handle, while still marking taller obstacles that require path deviation.

NVIDIA's **nvblox** package generates 3D costmaps from depth camera data using GPU-accelerated TSDF (Truncated Signed Distance Field) reconstruction. This provides richer obstacle information than traditional 2D costmaps:

```bash
# Launch nvblox for 3D costmap generation
ros2 launch nvblox_ros nvblox.launch.py \
  from_depth:=True \
  global_frame:=odom
```

## Summary

Isaac ROS brings GPU acceleration to the ROS 2 ecosystem, enabling real-time VSLAM, 3D reconstruction, and deep learning inference on robotic hardware. Combined with the Nav2 stack, these components form a complete autonomous navigation solution for humanoid robots. In the next chapter, we tackle the critical challenge of **sim-to-real transfer** -- bridging the gap between Isaac Sim's virtual environments and physical deployment on NVIDIA Jetson edge devices.
