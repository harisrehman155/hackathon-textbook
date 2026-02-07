---
sidebar_position: 3
title: "Week 10: Sim-to-Real Transfer"
---

# Sim-to-Real Transfer

## The Sim-to-Real Gap

Every robotics team that trains a policy in simulation eventually confronts the same frustrating reality: a controller that performs flawlessly in simulation stumbles, oscillates, or fails entirely on the physical robot. This discrepancy is known as the **sim-to-real gap**, and it arises from fundamental differences between simulation and reality:

- **Visual differences.** Simulated images, even photorealistic ones, lack the noise, lens distortion, motion blur, and lighting variability of real cameras.
- **Physics differences.** Simulated contact dynamics are approximations. Real-world friction is anisotropic, joint backlash is nonlinear, and actuator responses have delays and saturations that simulators simplify.
- **Dynamics differences.** Mass distributions, center of gravity, cable stiffness, and gear train compliance are difficult to model exactly.

The goal of sim-to-real transfer is not to make simulation perfect -- that is impossible. Instead, we train policies that are **robust to imperfection**, so they perform well despite the inevitable differences.

## Domain Randomization

Domain randomization is the most widely used technique for closing the sim-to-real gap. The core idea is to train across a wide distribution of simulation parameters so that the real world appears as "just another variation" the policy has already encountered.

### Visual Domain Randomization

Vary the visual appearance of the simulation during training:

- Lighting intensity, color, and direction
- Texture and color of surfaces
- Camera position offsets and field-of-view jitter
- Background distractors and clutter

### Physics Domain Randomization

Vary the physical parameters of the simulation:

```python
# Example: Randomizing physics parameters in Isaac Sim
import numpy as np

def randomize_dynamics(robot_articulation):
    """Apply random perturbations to robot dynamics parameters."""
    num_joints = robot_articulation.num_dof

    # Randomize joint friction
    friction = np.random.uniform(0.01, 0.15, size=num_joints)
    robot_articulation.set_joint_friction(friction)

    # Randomize joint damping (+/- 30% of nominal)
    nominal_damping = robot_articulation.get_joint_damping()
    scale = np.random.uniform(0.7, 1.3, size=num_joints)
    robot_articulation.set_joint_damping(nominal_damping * scale)

    # Randomize link masses (+/- 15% of nominal)
    for link in robot_articulation.get_links():
        nominal_mass = link.get_mass()
        link.set_mass(nominal_mass * np.random.uniform(0.85, 1.15))

    # Randomize ground friction coefficient
    ground_material = robot_articulation.get_ground_material()
    ground_material.set_static_friction(np.random.uniform(0.4, 1.2))
    ground_material.set_dynamic_friction(np.random.uniform(0.3, 1.0))
    ground_material.set_restitution(np.random.uniform(0.0, 0.3))
```

### Dynamics Randomization

Add noise and delays to actuator commands and sensor observations:

```python
def apply_actuator_randomization(action, step_count):
    """Simulate real-world actuator imperfections."""
    # Add Gaussian noise to action commands
    action_noise = np.random.normal(0, 0.02, size=action.shape)
    noisy_action = action + action_noise

    # Simulate random communication latency (1-3 timesteps)
    delay = np.random.randint(1, 4)

    # Simulate actuator strength variation (+/- 10%)
    strength_scale = np.random.uniform(0.9, 1.1, size=action.shape)
    noisy_action *= strength_scale

    return noisy_action, delay
```

## Reinforcement Learning for Robot Control

Reinforcement learning (RL) is the dominant paradigm for training locomotion and manipulation controllers in simulation. The robot (agent) interacts with the environment, receives observations, takes actions, and receives reward signals that guide learning.

### The Training Loop

The sim-to-real RL workflow follows a cycle:

1. **Simulate** -- Run thousands of parallel environments in Isaac Sim
2. **Train** -- Update the policy network using collected experience
3. **Evaluate** -- Test the policy in held-out simulation conditions
4. **Deploy** -- Transfer the trained model to real hardware

Below is a training configuration for a humanoid locomotion policy using NVIDIA Isaac Lab (the RL training framework built on Isaac Sim):

```python
# humanoid_locomotion_config.py
from omni.isaac.lab.envs import ManagerBasedRLEnvCfg
from omni.isaac.lab.managers import ObservationGroupCfg, RewardTermCfg

class HumanoidLocomotionEnvCfg(ManagerBasedRLEnvCfg):
    """Configuration for humanoid walking policy training."""

    # Simulation settings
    sim_dt = 0.005              # 200 Hz physics
    policy_dt = 0.02            # 50 Hz policy
    num_envs = 4096             # Parallel environments
    episode_length_s = 20.0     # Episode duration

    # Observation space
    observations = ObservationGroupCfg(
        policy={
            "base_lin_vel": {"scale": 2.0},       # Base linear velocity
            "base_ang_vel": {"scale": 0.25},       # Base angular velocity
            "projected_gravity": {"scale": 1.0},   # Gravity in body frame
            "joint_pos": {"scale": 1.0},           # Joint positions
            "joint_vel": {"scale": 0.05},          # Joint velocities
            "actions_prev": {"scale": 1.0},        # Previous actions
            "command": {"scale": 1.0},             # Velocity command
        }
    )

    # Reward terms
    rewards = {
        "tracking_lin_vel": RewardTermCfg(weight=1.5),
        "tracking_ang_vel": RewardTermCfg(weight=0.8),
        "lin_vel_z_penalty": RewardTermCfg(weight=-2.0),
        "ang_vel_xy_penalty": RewardTermCfg(weight=-0.05),
        "torque_penalty": RewardTermCfg(weight=-0.0001),
        "joint_acceleration_penalty": RewardTermCfg(weight=-2.5e-7),
        "feet_air_time": RewardTermCfg(weight=1.0),
        "stumble_penalty": RewardTermCfg(weight=-1.0),
        "termination_penalty": RewardTermCfg(weight=-200.0),
    }

    # Domain randomization ranges
    randomization = {
        "friction_range": [0.5, 1.25],
        "added_mass_range": [-1.0, 3.0],    # kg added to torso
        "push_interval_s": 8,                # Random push every 8s
        "push_vel_xy_range": [-0.5, 0.5],   # m/s random push
        "action_delay_range": [0, 2],        # Timesteps of delay
        "action_noise_std": 0.02,
    }
```

Train the policy using PPO (Proximal Policy Optimization):

```bash
# Train humanoid locomotion with Isaac Lab
python train.py \
  --task=HumanoidLocomotion \
  --num_envs=4096 \
  --max_iterations=5000 \
  --headless \
  --seed=42
```

## Transfer Learning Strategies

Beyond domain randomization, several additional strategies improve sim-to-real transfer:

**System Identification.** Measure the real robot's physical parameters (joint friction, link masses, actuator response curves) and calibrate the simulator to match. This reduces the baseline gap that randomization must cover.

**Teacher-Student Distillation.** Train a "teacher" policy in simulation with access to privileged information (ground truth contact forces, exact terrain height map). Then train a "student" policy that uses only real-world-available observations (joint encoders, IMU, cameras) to mimic the teacher. The student learns to infer the privileged information implicitly.

**Adaptive Domain Randomization.** Start with narrow randomization ranges and progressively widen them as the policy improves. This prevents the optimization from being overwhelmed by excessively difficult variations early in training.

## Deploying to NVIDIA Jetson

Once a policy is trained, it must run on edge hardware aboard the robot. The **NVIDIA Jetson** family (Orin Nano, Orin NX, AGX Orin) provides GPU-accelerated inference in a compact, power-efficient form factor.

### Edge Computing Constraints

| Platform | GPU Cores | AI Performance | Power | RAM |
|----------|-----------|---------------|-------|-----|
| Jetson Orin Nano | 1024 CUDA | 40 TOPS | 7-15W | 4-8 GB |
| Jetson Orin NX | 1024 CUDA | 70-100 TOPS | 10-25W | 8-16 GB |
| AGX Orin | 2048 CUDA | 200-275 TOPS | 15-60W | 32-64 GB |
| Training Workstation (RTX 4090) | 16384 CUDA | 1321 TOPS | 450W | 24 GB VRAM |

The performance gap between training hardware and deployment hardware makes **model optimization** essential.

### Model Optimization for Edge Deployment

**TensorRT** converts PyTorch or ONNX models into optimized inference engines that exploit Jetson's GPU architecture:

```python
# export_policy_to_tensorrt.py
import torch
import tensorrt as trt

# Load the trained PyTorch policy
policy = torch.load("humanoid_policy_checkpoint.pt")
policy.eval()

# Export to ONNX format
dummy_input = torch.randn(1, 48)  # observation dimension
torch.onnx.export(
    policy,
    dummy_input,
    "humanoid_policy.onnx",
    input_names=["observations"],
    output_names=["actions"],
    dynamic_axes={"observations": {0: "batch_size"}, "actions": {0: "batch_size"}},
    opset_version=17
)

# Convert ONNX to TensorRT engine
# Run on the Jetson target device for architecture-specific optimization
```

```bash
# On the Jetson device: convert ONNX to TensorRT with FP16 quantization
/usr/src/tensorrt/bin/trtexec \
  --onnx=humanoid_policy.onnx \
  --saveEngine=humanoid_policy_fp16.engine \
  --fp16 \
  --workspace=1024
```

**Quantization** reduces model precision from FP32 to FP16 or INT8. FP16 quantization typically halves memory usage and doubles throughput with negligible accuracy loss. INT8 quantization provides further gains but requires a calibration dataset to maintain accuracy.

### The "Train in Cloud, Deploy on Edge" Paradigm

The modern robotics deployment pipeline separates training from inference:

```
+---------------------------+        +---------------------------+
|   CLOUD / WORKSTATION     |        |     EDGE (JETSON)         |
|                           |        |                           |
|  Isaac Sim (4096 envs)    |        |  TensorRT Engine (FP16)   |
|  PPO Training (GPU)       | -----> |  Isaac ROS (VSLAM, Nav2)  |
|  Model Export (ONNX)      |  ship  |  Real-time Control Loop   |
|  TensorRT Optimization    |  model |  50 Hz policy inference   |
+---------------------------+        +---------------------------+
```

The training phase is compute-intensive but runs offline. The deployment phase must meet real-time constraints (sub-20ms inference latency) within a strict power budget (15-60W). This separation lets teams iterate on policies using massive cloud GPU clusters while deploying lightweight, optimized models on the robot.

### Deployment Workflow

```bash
# 1. Copy the optimized model to the Jetson
scp humanoid_policy_fp16.engine jetson@192.168.1.100:~/models/

# 2. On the Jetson, launch the inference node
ros2 launch humanoid_control policy_inference.launch.py \
  model_path:=/home/jetson/models/humanoid_policy_fp16.engine \
  policy_frequency:=50.0 \
  use_sim_time:=False

# 3. Launch Isaac ROS perception stack
ros2 launch isaac_ros_visual_slam isaac_ros_visual_slam.launch.py

# 4. Launch Nav2 for autonomous navigation
ros2 launch nav2_bringup navigation_launch.py \
  params_file:=/home/jetson/config/nav2_params.yaml
```

## Summary

Sim-to-real transfer is the bridge between the virtual and physical worlds. Domain randomization trains policies that are robust to simulation inaccuracies, reinforcement learning provides the optimization framework for complex locomotion behaviors, and NVIDIA's Jetson platform enables real-time deployment at the edge. The combination of Isaac Sim for training, TensorRT for optimization, and Jetson for deployment forms a complete pipeline from simulated experiment to walking humanoid robot. This "train in cloud, deploy on edge" paradigm is the operational backbone of modern physical AI development.
