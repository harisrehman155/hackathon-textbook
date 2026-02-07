---
sidebar_position: 3
title: "Week 3: ROS 2 Fundamentals"
---

# ROS 2 Fundamentals

The Robot Operating System 2 (ROS 2) is the de facto middleware for modern robotics. It is not an operating system in the traditional sense -- it is a collection of libraries, tools, and conventions that provide the plumbing for building complex robotic systems. This chapter introduces the architecture of ROS 2, explains why it replaced ROS 1, and walks you through your first working ROS 2 node.

## Why ROS 2?

ROS 1, released in 2007, was transformative for robotics research. However, it had fundamental limitations that prevented its use in production and safety-critical systems:

| Limitation in ROS 1 | Solution in ROS 2 |
|---|---|
| Single point of failure (roscore master) | Decentralized discovery via DDS (no master node) |
| No real-time support | Built on DDS with real-time capable executors |
| No built-in security | DDS-Security for authentication, encryption, access control |
| Limited to Linux | Cross-platform: Linux, macOS, Windows |
| Python 2 only | Python 3 native |
| Unreliable networking | QoS (Quality of Service) profiles for tunable reliability |

**DDS (Data Distribution Service)** is the key architectural change. DDS is an industry standard for real-time publish-subscribe communication, used in military systems, air traffic control, and medical devices. By building on DDS, ROS 2 inherits decades of battle-tested networking infrastructure.

## Core Concepts

### Nodes

A **node** is the fundamental unit of computation in ROS 2. Each node is a process (or a thread within a process) that performs a specific task -- reading a sensor, running a control algorithm, planning a path. A complete robotic system is composed of many nodes communicating with each other.

Design principle: each node should do one thing well. A camera driver node reads frames; a separate detection node runs YOLO; a third node plans grasps based on detections.

### Packages

A **package** is the unit of organization. It contains nodes, launch files, configuration, message definitions, and build instructions. Packages are the building blocks you share, install, and depend on.

### Workspaces

A **workspace** is a directory where you develop and build packages. ROS 2 uses the `colcon` build tool to compile packages within a workspace.

## Installing ROS 2 Humble on Ubuntu 22.04

ROS 2 Humble Hawksbill is the current LTS (Long Term Support) release, supported until 2027. Here is the installation process:

```bash
# Set locale
sudo apt update && sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8

# Add the ROS 2 apt repository
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) \
  signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
  http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" \
  | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

# Install ROS 2 Humble (desktop includes rviz, rqt, demos)
sudo apt update
sudo apt install ros-humble-desktop -y

# Source the setup script (add to ~/.bashrc for persistence)
source /opt/ros/humble/setup.bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc

# Install colcon build tool
sudo apt install python3-colcon-common-extensions -y
```

Verify the installation by running the built-in talker/listener demo:

```bash
# Terminal 1
ros2 run demo_nodes_cpp talker

# Terminal 2
ros2 run demo_nodes_cpp listener
```

If you see the listener printing messages from the talker, your installation is working.

## Creating Your First ROS 2 Workspace

```bash
# Create workspace directory structure
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src

# Create a Python package
ros2 pkg create --build-type ament_python my_first_package \
  --dependencies rclpy std_msgs

# Build the workspace
cd ~/ros2_ws
colcon build
source install/setup.bash
```

The `colcon build` command compiles all packages in the `src` directory. The `install/setup.bash` script adds the built packages to your environment so ROS 2 can find them.

## Writing Your First Publisher Node

Let us write a complete publisher node that sends messages to a topic. This is the "Hello World" of ROS 2 development.

```python
#!/usr/bin/env python3
"""
my_first_package/my_first_package/simple_publisher.py

A minimal ROS 2 publisher node that sends string messages
to the 'robot_status' topic once per second.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class SimplePublisher(Node):
    """Publishes status messages at 1 Hz."""

    def __init__(self):
        # Initialize the node with the name 'simple_publisher'
        super().__init__('simple_publisher')

        # Create a publisher on the 'robot_status' topic
        # Queue size of 10 means up to 10 messages can be buffered
        self.publisher_ = self.create_publisher(String, 'robot_status', 10)

        # Create a timer that fires every 1.0 second
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.count = 0

        self.get_logger().info('Simple Publisher node has started.')

    def timer_callback(self):
        """Called every 1 second by the timer."""
        msg = String()
        msg.data = f'Robot status update #{self.count}: All systems nominal'
        self.publisher_.publish(msg)
        self.get_logger().info(f'Published: "{msg.data}"')
        self.count += 1


def main(args=None):
    # Initialize the ROS 2 client library
    rclpy.init(args=args)

    # Create the node
    node = SimplePublisher()

    try:
        # Spin the node so callbacks are called
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Clean up
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Anatomy of the Node

1. **`rclpy.init()`** -- initializes the ROS 2 client library. Must be called before creating any nodes.
2. **`Node.__init__('simple_publisher')`** -- registers this node with the ROS 2 graph under the given name.
3. **`create_publisher(String, 'robot_status', 10)`** -- declares that this node will publish `String` messages on the `robot_status` topic with a queue depth of 10.
4. **`create_timer(1.0, self.timer_callback)`** -- schedules `timer_callback` to execute every 1.0 second.
5. **`rclpy.spin(node)`** -- enters an event loop, processing callbacks (timers, subscriptions, services) until the node is shut down.

To register this script as a runnable ROS 2 node, you add an entry point in `setup.py`:

```python
entry_points={
    'console_scripts': [
        'simple_publisher = my_first_package.simple_publisher:main',
    ],
},
```

Then rebuild and run:

```bash
cd ~/ros2_ws
colcon build --packages-select my_first_package
source install/setup.bash
ros2 run my_first_package simple_publisher
```

In another terminal, you can verify messages are flowing:

```bash
ros2 topic echo /robot_status
```

## Key CLI Tools

ROS 2 provides powerful command-line tools for introspection:

```bash
ros2 node list          # List all active nodes
ros2 topic list         # List all active topics
ros2 topic info /robot_status   # Show publishers/subscribers for a topic
ros2 topic hz /robot_status     # Measure the publishing rate
ros2 interface show std_msgs/msg/String  # Show message structure
```

These tools are indispensable for debugging. You will use them constantly throughout this course.

In the next chapter, we will explore the full range of ROS 2 communication patterns -- topics, services, and actions -- and learn when to use each one.
