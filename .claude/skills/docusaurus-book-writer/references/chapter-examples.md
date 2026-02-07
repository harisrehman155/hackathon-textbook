# Chapter Writing Examples

## Good Chapter Opening
```
# ROS 2 Fundamentals

The Robot Operating System 2 (ROS 2) is not actually an operating system — it is a middleware
framework that provides the plumbing for robot software. Think of it as the nervous system of
a robot: it handles communication between different software components (nodes) that each
control a specific function like vision, navigation, or motor control.
```

## Code Example Formatting
Always wrap code in fenced blocks with language identifiers:

```python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher_ = self.create_publisher(String, 'topic', 10)
        timer_period = 0.5
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        msg = String()
        msg.data = 'Hello from Physical AI!'
        self.publisher_.publish(msg)
```

## Summary Section Format
```
## Summary

- ROS 2 uses a publish-subscribe model for inter-node communication
- Nodes are independent processes that can be written in Python or C++
- Topics carry typed messages between publishers and subscribers
- The DDS middleware provides reliable, real-time communication
```

## Domain-Specific Terms to Use Accurately
- ROS 2 Humble (not "ROS 2" generically when referring to installation)
- rclpy (Python client library for ROS 2)
- URDF (Unified Robot Description Format)
- SDF (Simulation Description Format)
- Nav2 (Navigation 2 stack)
- VSLAM (Visual Simultaneous Localization and Mapping)
- VLA (Vision-Language-Action)
- DH Convention (Denavit-Hartenberg)
- ZMP (Zero Moment Point)
