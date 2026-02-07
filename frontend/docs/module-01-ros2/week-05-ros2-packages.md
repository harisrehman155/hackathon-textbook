---
sidebar_position: 5
title: "Week 5: Building ROS 2 Packages"
---

# Building ROS 2 Packages

As your robotic system grows from a single node to dozens of interconnected components, organization becomes critical. ROS 2 **packages** are the unit of software distribution and dependency management. This chapter covers package structure, launch files for orchestrating multi-node systems, parameter management, and best practices for bridging Python AI agents into the ROS 2 ecosystem.

## ROS 2 Package Structure

A Python-based ROS 2 package created with `ament_python` has the following layout:

```
my_robot_package/
├── my_robot_package/          # Python module (same name as package)
│   ├── __init__.py
│   ├── sensor_node.py         # A ROS 2 node
│   ├── planner_node.py        # Another node
│   └── utils/                 # Shared utilities
│       ├── __init__.py
│       └── math_helpers.py
├── launch/                    # Launch files
│   └── robot_bringup.launch.py
├── config/                    # YAML parameter files
│   └── robot_params.yaml
├── test/                      # Unit and integration tests
│   └── test_planner.py
├── package.xml                # Package metadata and dependencies
├── setup.py                   # Python build configuration
├── setup.cfg                  # Entry point configuration
└── resource/
    └── my_robot_package       # Marker file for ament index
```

### package.xml

The `package.xml` file declares the package identity, description, license, and -- most importantly -- its dependencies:

```xml
<?xml version="1.0"?>
<?xml-model href="http://download.ros.org/schema/package_format3.xsd"
  schematypens="http://www.w3.org/2001/XMLSchema"?>
<package format="3">
  <name>my_robot_package</name>
  <version>0.1.0</version>
  <description>Physical AI robot control package</description>
  <maintainer email="dev@example.com">Your Name</maintainer>
  <license>Apache-2.0</license>

  <!-- Build tool -->
  <buildtool_depend>ament_python</buildtool_depend>

  <!-- Runtime dependencies -->
  <exec_depend>rclpy</exec_depend>
  <exec_depend>std_msgs</exec_depend>
  <exec_depend>sensor_msgs</exec_depend>
  <exec_depend>geometry_msgs</exec_depend>
  <exec_depend>nav2_msgs</exec_depend>

  <!-- Test dependencies -->
  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_pep257</test_depend>
  <test_depend>python3-pytest</test_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

Every dependency you `import` in your Python code must be declared here. The `colcon` build tool and `rosdep` use these declarations to resolve and install dependencies.

### setup.py

The `setup.py` file registers your nodes as executable entry points and includes non-Python data files (launch files, configs):

```python
from setuptools import setup
import os
from glob import glob

package_name = 'my_robot_package'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        # Register package with ament index
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        # Include package.xml
        ('share/' + package_name, ['package.xml']),
        # Include all launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),
        # Include all config files
        (os.path.join('share', package_name, 'config'),
            glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    entry_points={
        'console_scripts': [
            'sensor_node = my_robot_package.sensor_node:main',
            'planner_node = my_robot_package.planner_node:main',
        ],
    },
)
```

## Launch Files

Launch files start multiple nodes, set parameters, remap topics, and configure the entire system in a single command. ROS 2 launch files are written in Python, which provides full programmatic flexibility.

```python
"""
launch/robot_bringup.launch.py

Brings up the complete robot system: sensor processing,
planning, and control nodes with their parameters.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    # Locate the config directory
    pkg_share = get_package_share_directory('my_robot_package')
    params_file = os.path.join(pkg_share, 'config', 'robot_params.yaml')

    # Declare a launch argument for simulation mode
    sim_mode_arg = DeclareLaunchArgument(
        'use_sim',
        default_value='false',
        description='Whether to run in simulation mode'
    )

    # Sensor processing node
    sensor_node = Node(
        package='my_robot_package',
        executable='sensor_node',
        name='sensor_processor',
        parameters=[params_file],
        remappings=[
            ('/camera/image_raw', '/realsense/color/image_raw'),
        ],
        output='screen'
    )

    # Planner node
    planner_node = Node(
        package='my_robot_package',
        executable='planner_node',
        name='motion_planner',
        parameters=[
            params_file,
            {'use_sim': LaunchConfiguration('use_sim')}
        ],
        output='screen'
    )

    return LaunchDescription([
        sim_mode_arg,
        LogInfo(msg='Starting robot system...'),
        sensor_node,
        planner_node,
    ])
```

Run the launch file with:

```bash
ros2 launch my_robot_package robot_bringup.launch.py use_sim:=true
```

This single command starts both nodes with their parameters loaded and topics remapped. The `remappings` feature is powerful -- it lets you connect nodes designed independently by redirecting their topic names.

## Parameter Management with YAML

Hard-coding values in source code makes systems brittle. ROS 2 parameters let you externalize configuration into YAML files that can be swapped without recompiling.

```yaml
# config/robot_params.yaml
sensor_processor:
  ros__parameters:
    camera_topic: "/realsense/color/image_raw"
    depth_topic: "/realsense/depth/image_rect_raw"
    detection_confidence_threshold: 0.75
    max_detection_distance: 5.0  # meters
    publish_rate: 30.0           # Hz

motion_planner:
  ros__parameters:
    max_linear_velocity: 1.5     # m/s
    max_angular_velocity: 2.0    # rad/s
    goal_tolerance: 0.1          # meters
    planner_frequency: 10.0      # Hz
    use_sim: false
```

Access these parameters inside your node:

```python
class SensorProcessor(Node):
    def __init__(self):
        super().__init__('sensor_processor')

        # Declare parameters with default values
        self.declare_parameter('detection_confidence_threshold', 0.5)
        self.declare_parameter('max_detection_distance', 3.0)
        self.declare_parameter('publish_rate', 30.0)

        # Read parameter values
        self.confidence_threshold = (
            self.get_parameter('detection_confidence_threshold')
            .get_parameter_value().double_value
        )
        self.max_distance = (
            self.get_parameter('max_detection_distance')
            .get_parameter_value().double_value
        )

        rate = (
            self.get_parameter('publish_rate')
            .get_parameter_value().double_value
        )
        self.timer = self.create_timer(1.0 / rate, self.process_frame)

        self.get_logger().info(
            f'Sensor processor initialized: '
            f'confidence={self.confidence_threshold}, '
            f'max_dist={self.max_distance}m'
        )
```

Parameters can also be changed at runtime from the command line:

```bash
ros2 param set /sensor_processor detection_confidence_threshold 0.9
```

## Bridging Python AI Agents to ROS 2

A key pattern in modern Physical AI is connecting deep learning inference pipelines (often written in pure Python with PyTorch or TensorFlow) to the ROS 2 ecosystem. The `rclpy` library makes this straightforward:

```python
#!/usr/bin/env python3
"""
A ROS 2 node that wraps a PyTorch object detection model
and publishes detections on a topic.
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import torch
import json


class AIDetectionNode(Node):
    """Bridges a PyTorch model into the ROS 2 graph."""

    def __init__(self):
        super().__init__('ai_detection_node')
        self.bridge = CvBridge()

        # Load a pretrained model
        self.model = torch.hub.load(
            'ultralytics/yolov5', 'yolov5s', pretrained=True
        )
        self.model.eval()
        self.get_logger().info('YOLOv5 model loaded.')

        # Subscribe to camera images
        self.image_sub = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10
        )

        # Publish detections as JSON strings
        self.detection_pub = self.create_publisher(
            String, '/detections', 10
        )

    def image_callback(self, msg: Image):
        # Convert ROS Image to OpenCV format
        cv_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

        # Run inference
        results = self.model(cv_image)
        detections = results.pandas().xyxy[0].to_dict(orient='records')

        # Publish detections
        det_msg = String()
        det_msg.data = json.dumps(detections)
        self.detection_pub.publish(det_msg)
        self.get_logger().info(f'Detected {len(detections)} objects.')


def main(args=None):
    rclpy.init(args=args)
    node = AIDetectionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
```

This pattern -- subscribe to sensor data, run AI inference, publish results -- is the standard way to integrate machine learning into robotic systems.

## Best Practices for Package Organization

1. **One concern per package.** Do not put your perception, planning, and control code in a single package. Split them so they can be developed and tested independently.
2. **Use interfaces packages.** Put custom message, service, and action definitions in a separate `_interfaces` package (e.g., `my_robot_interfaces`). This avoids circular dependencies.
3. **Never hard-code topic names.** Use parameters or remappings so nodes can be reused in different contexts.
4. **Write launch files from the start.** Even for two nodes, a launch file documents how your system is intended to run.
5. **Pin your dependencies.** Specify exact package versions in `package.xml` when deploying to production hardware.
6. **Test at every level.** Use `pytest` for unit tests, `launch_testing` for integration tests, and simulation for system-level validation.

With the skills covered in this module -- ROS 2 nodes, communication patterns, packages, launch files, and parameter management -- you have the foundation to build real robotic software systems. In Module 2, we will put these skills to work inside simulation environments, where you can iterate rapidly before deploying to physical hardware.
