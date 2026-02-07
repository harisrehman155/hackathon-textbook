---
sidebar_position: 4
title: "Week 4: ROS 2 Communication Patterns"
---

# ROS 2 Communication Patterns

ROS 2 provides three primary communication patterns: **Topics**, **Services**, and **Actions**. Choosing the right pattern for a given interaction is a core design skill in robotics software engineering. This chapter explains each pattern, provides guidance on when to use which, and includes complete Python code examples.

## Topics: Publish/Subscribe

Topics are the most common communication pattern in ROS 2. A **publisher** sends messages to a named topic; one or more **subscribers** receive those messages. The publisher does not know (or care) who is listening, and subscribers do not know who is publishing. This decoupling is what makes ROS 2 systems modular and scalable.

**Use topics when:**
- Data flows continuously (sensor streams, state estimates, commands)
- You need one-to-many or many-to-many communication
- The publisher should not block waiting for a response

### Writing a Subscriber Node

Building on the publisher from Week 3, here is a subscriber that listens on the same topic:

```python
#!/usr/bin/env python3
"""
A ROS 2 subscriber that listens to the 'robot_status' topic
and processes incoming messages.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class StatusSubscriber(Node):
    """Subscribes to robot status messages."""

    def __init__(self):
        super().__init__('status_subscriber')

        # Create a subscription to the 'robot_status' topic
        self.subscription = self.create_subscription(
            String,                # Message type
            'robot_status',        # Topic name
            self.status_callback,  # Callback function
            10                     # Queue size
        )
        self.get_logger().info('Status Subscriber is ready and listening.')

    def status_callback(self, msg: String):
        """Called whenever a new message arrives on 'robot_status'."""
        self.get_logger().info(f'Received: "{msg.data}"')

        # Example: parse the message and react
        if 'error' in msg.data.lower():
            self.get_logger().warn('Error detected in robot status!')


def main(args=None):
    rclpy.init(args=args)
    node = StatusSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

The `create_subscription` call mirrors `create_publisher` -- you specify the message type, topic name, callback, and queue size. Every time a message arrives, the callback is invoked.

## Services: Request/Response

A **service** implements a synchronous request/response pattern. A client sends a request and blocks (or awaits) until the server returns a response. Unlike topics, services are one-to-one and bidirectional.

**Use services when:**
- You need a discrete query with a definite answer (e.g., "What is the current battery level?")
- The operation completes quickly (under a few hundred milliseconds)
- You need confirmation that the operation succeeded

### Defining a Custom Service

First, define the service interface. Create a file `srv/GetBatteryLevel.srv` in your package:

```
# Request (above the dashes)
string robot_id
---
# Response (below the dashes)
float32 battery_percentage
string status
bool is_charging
```

### Implementing the Service Server

```python
#!/usr/bin/env python3
"""
A ROS 2 service server that reports battery status.
"""

import rclpy
from rclpy.node import Node
from my_robot_interfaces.srv import GetBatteryLevel


class BatteryService(Node):
    """Provides battery level information via a service."""

    def __init__(self):
        super().__init__('battery_service')

        # Create the service server
        self.srv = self.create_service(
            GetBatteryLevel,           # Service type
            'get_battery_level',       # Service name
            self.handle_battery_request  # Callback
        )

        # Simulated battery state
        self.battery_level = 85.0
        self.charging = False

        self.get_logger().info('Battery Service is running.')

    def handle_battery_request(self, request, response):
        """Handle an incoming service request."""
        self.get_logger().info(
            f'Battery request received for robot: {request.robot_id}'
        )

        response.battery_percentage = self.battery_level
        response.is_charging = self.charging

        if self.battery_level > 50.0:
            response.status = 'healthy'
        elif self.battery_level > 20.0:
            response.status = 'low'
        else:
            response.status = 'critical'

        self.get_logger().info(
            f'Responding: {response.battery_percentage}% ({response.status})'
        )
        return response


def main(args=None):
    rclpy.init(args=args)
    node = BatteryService()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Calling the Service from a Client

```python
#!/usr/bin/env python3
"""A ROS 2 service client that queries battery level."""

import rclpy
from rclpy.node import Node
from my_robot_interfaces.srv import GetBatteryLevel


class BatteryClient(Node):
    def __init__(self):
        super().__init__('battery_client')
        self.client = self.create_client(GetBatteryLevel, 'get_battery_level')

        # Wait for the service to become available
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Waiting for battery service...')

    def send_request(self, robot_id: str):
        request = GetBatteryLevel.Request()
        request.robot_id = robot_id

        future = self.client.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        return future.result()


def main(args=None):
    rclpy.init(args=args)
    client = BatteryClient()
    response = client.send_request('robot_01')
    client.get_logger().info(
        f'Battery: {response.battery_percentage}% | '
        f'Status: {response.status} | '
        f'Charging: {response.is_charging}'
    )
    client.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
```

Notice the asynchronous call pattern: `call_async` returns a `Future`, and `spin_until_future_complete` blocks until the response arrives. This is the recommended pattern in ROS 2 because it keeps the node's executor responsive.

## Actions: Long-Running Tasks with Feedback

**Actions** are the most sophisticated communication pattern. They are designed for long-running tasks where the client needs to receive periodic progress feedback and may want to cancel the task mid-execution.

**Use actions when:**
- The task takes more than a few seconds (navigation to a waypoint, picking up an object)
- You need progress feedback during execution
- The client may need to cancel the task

An action has three parts:
1. **Goal** -- the client sends a goal to the server (e.g., "navigate to coordinates (3.0, 5.0)")
2. **Feedback** -- the server periodically sends progress updates (e.g., "distance remaining: 2.3 m")
3. **Result** -- the server sends a final result when the task completes (e.g., "arrived successfully")

```python
# Conceptual action definition: NavigateToPoint.action
# Goal
float64 target_x
float64 target_y
---
# Result
bool success
float64 total_time
---
# Feedback
float64 distance_remaining
float64 estimated_time_remaining
```

The ROS 2 action server/client APIs follow a state machine: the goal is submitted, the server accepts or rejects it, feedback flows back during execution, and a result is delivered upon completion or cancellation.

## Quality of Service (QoS) Profiles

QoS profiles let you tune the reliability and behavior of each communication channel. Key policies include:

| Policy | Options | Use Case |
|---|---|---|
| **Reliability** | `RELIABLE` or `BEST_EFFORT` | Sensor data (best effort) vs. commands (reliable) |
| **Durability** | `VOLATILE` or `TRANSIENT_LOCAL` | Late-joining subscribers need last message |
| **History** | `KEEP_LAST(N)` or `KEEP_ALL` | How many messages to buffer |
| **Deadline** | Duration | Detect if a publisher stops sending |

```python
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

# QoS for sensor data: fast, but okay to drop messages
sensor_qos = QoSProfile(
    reliability=ReliabilityPolicy.BEST_EFFORT,
    history=HistoryPolicy.KEEP_LAST,
    depth=5
)

# QoS for commands: every message must arrive
command_qos = QoSProfile(
    reliability=ReliabilityPolicy.RELIABLE,
    history=HistoryPolicy.KEEP_LAST,
    depth=10
)
```

Mismatched QoS between publisher and subscriber is a common source of bugs -- the subscriber will silently receive no messages if the policies are incompatible. Always check QoS compatibility when debugging silent topic failures.

## Choosing the Right Pattern

| Scenario | Pattern | Why |
|---|---|---|
| Streaming camera images | Topic | Continuous, one-to-many |
| Querying a map for a path | Service | Discrete request, fast response |
| Sending a robot to a goal pose | Action | Long-running, needs feedback and cancel |
| Publishing joint states at 100 Hz | Topic | High-frequency continuous data |
| Triggering an emergency stop | Service | Immediate, needs confirmation |

In the next chapter, we will learn how to organize all of these nodes, topics, services, and actions into well-structured ROS 2 packages with launch files and configuration management.
