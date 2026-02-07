---
sidebar_position: 1
title: "Week 11: Humanoid Robot Kinematics"
---

# Humanoid Robot Kinematics

A humanoid robot is, at its mechanical core, a branching chain of rigid links connected by joints. Understanding how those joints combine to produce motion -- how a shoulder rotation and an elbow bend place a hand at a precise point in space -- is the domain of **kinematics**. This chapter covers the mathematical foundations that make humanoid movement possible: forward kinematics, inverse kinematics, locomotion, and grasping.

## Degrees of Freedom in the Humanoid Body

Every independent axis of motion in a robot is one **degree of freedom (DOF)**. A simple revolute joint (like a hinge) contributes one DOF. A ball-and-socket joint (like a human shoulder) can be modeled as three revolute joints, contributing three DOF.

Modern humanoid robots typically have between 20 and 44+ DOF:

| Body Region | Typical DOF | Function |
|---|---|---|
| Head/Neck | 2--3 | Pan, tilt, gaze tracking |
| Each Arm | 6--7 | Reaching, manipulation |
| Torso/Waist | 2--3 | Bending, twisting |
| Each Leg | 6 | Walking, balancing, crouching |
| Each Hand | 5--16 | Grasping, dexterous manipulation |

A 6-DOF arm is the minimum needed to place an end-effector at an arbitrary position and orientation in 3D space. A 7th DOF (a redundant joint) provides additional flexibility, allowing the robot to reach around obstacles or optimize for secondary objectives like joint-limit avoidance.

## Forward Kinematics

**Forward kinematics (FK)** answers the question: *given all joint angles, where is the end-effector?* The answer is computed by chaining together transformation matrices -- one for each link in the kinematic chain.

### The Denavit-Hartenberg Convention

The **Denavit-Hartenberg (DH) convention** provides a systematic way to assign coordinate frames to each joint and describe the geometric relationship between consecutive frames using exactly four parameters:

- **d** -- offset along the previous z-axis to the common normal
- **theta** -- angle about the previous z-axis (the joint variable for revolute joints)
- **a** -- length of the common normal (link length)
- **alpha** -- angle about the common normal between z-axes (link twist)

Each joint's transformation matrix is:

```
T_i = Rz(theta_i) * Tz(d_i) * Tx(a_i) * Rx(alpha_i)
```

The full FK solution is the product of all individual transforms from base to end-effector: `T_total = T_1 * T_2 * ... * T_n`.

### Python Example: Simple 2-Link Planar Forward Kinematics

```python
import numpy as np

def forward_kinematics_2link(theta1: float, theta2: float,
                              L1: float = 1.0, L2: float = 1.0):
    """
    Compute end-effector (x, y) for a 2-link planar arm.

    Args:
        theta1: Joint 1 angle in radians.
        theta2: Joint 2 angle in radians.
        L1: Length of link 1.
        L2: Length of link 2.

    Returns:
        Tuple of (x, y) position and intermediate joint position.
    """
    # Elbow position
    x1 = L1 * np.cos(theta1)
    y1 = L1 * np.sin(theta1)

    # End-effector position
    x2 = x1 + L2 * np.cos(theta1 + theta2)
    y2 = y1 + L2 * np.sin(theta1 + theta2)

    return (x2, y2), (x1, y1)


def dh_transform(theta, d, a, alpha):
    """
    Build a 4x4 homogeneous transformation matrix from DH parameters.
    """
    ct, st = np.cos(theta), np.sin(theta)
    ca, sa = np.cos(alpha), np.sin(alpha)
    return np.array([
        [ct, -st * ca,  st * sa, a * ct],
        [st,  ct * ca, -ct * sa, a * st],
        [ 0,       sa,       ca,      d],
        [ 0,        0,        0,      1],
    ])


# Example: 3-DOF arm with DH parameters
# Joint | theta | d   | a   | alpha
# 1     | q1    | 0.1 | 0.0 | pi/2
# 2     | q2    | 0.0 | 0.3 | 0
# 3     | q3    | 0.0 | 0.25| 0

q = [np.radians(45), np.radians(30), np.radians(-20)]
dh_params = [
    (q[0], 0.1, 0.0,  np.pi / 2),
    (q[1], 0.0, 0.3,  0.0),
    (q[2], 0.0, 0.25, 0.0),
]

T = np.eye(4)
for params in dh_params:
    T = T @ dh_transform(*params)

print("End-effector position (x, y, z):", T[:3, 3].round(4))
print("End-effector rotation matrix:\n", T[:3, :3].round(4))
```

## Inverse Kinematics

**Inverse kinematics (IK)** is the reverse problem: *given a desired end-effector pose, what joint angles achieve it?* IK is fundamentally harder than FK because:

1. **Multiple solutions** may exist (a human arm can reach the same point with elbow-up or elbow-down).
2. **No solution** may exist if the target is outside the workspace.
3. For robots with more than 6 DOF, **infinitely many solutions** exist (the system is underdetermined).

Common IK approaches include analytical (closed-form) solutions for specific robot geometries, the **Jacobian pseudo-inverse** method for iterative numerical solving, and modern optimization-based solvers like TRAC-IK or relaxed IK that incorporate joint limits and obstacle avoidance as constraints.

## Bipedal Locomotion Fundamentals

Walking is a controlled process of falling and catching yourself. The field formalizes this through two key models.

### The Linear Inverted Pendulum Model (LIPM)

The LIPM approximates a walking robot as a point mass atop a massless telescoping leg. By constraining the center of mass (CoM) to move at a constant height, the equations of motion simplify to a linear system. This simplification makes real-time gait planning tractable and forms the basis of most classical bipedal walkers.

### Zero Moment Point (ZMP)

The **Zero Moment Point** is the point on the ground where the net moment of all active forces (gravity, inertia) has zero horizontal component. For stable walking, the ZMP must remain within the **support polygon** -- the convex hull of the foot (or feet) in contact with the ground. If the ZMP leaves the support polygon, the robot will begin to tip and fall.

### Gait Phases

A single walking cycle consists of two primary phases per leg:

1. **Stance phase** -- the foot is on the ground, supporting weight. Subdivides into heel-strike, mid-stance, and toe-off.
2. **Swing phase** -- the foot is in the air, moving forward to the next foothold.

During **double support**, both feet are on the ground simultaneously, providing maximum stability. During **single support**, only one foot is grounded, and the ZMP constraint becomes tighter.

## Manipulation and Grasping

Placing a humanoid hand on an object is only half the problem. The robot must also **grasp** the object stably.

**Grasp planning** involves selecting contact points on the object surface. A grasp achieves **force closure** when the fingers can resist any external wrench (force and torque) applied to the object. Mathematically, this means the convex hull of the contact wrenches contains the origin in wrench space.

Modern grasp planners often use learned models -- trained on large datasets of objects and grasps in simulation -- to predict grasp success directly from depth images or point clouds. Tools like GraspNet and Contact-GraspNet have made data-driven grasp planning increasingly practical.

## Connecting Kinematics to Intelligence

Kinematics provides the mathematical language that translates between the abstract world of planned motions and the physical world of joint motors. Without FK, a robot cannot predict where its hand will go. Without IK, it cannot reach for a target. Without gait planning, it cannot walk. These algorithms run continuously in the background of every humanoid system -- the silent foundation upon which higher-level intelligence is built.

In the next chapter, we will explore the other side of the equation: how humans interact with these kinematic machines, and how we design robot behaviors that are safe, intuitive, and socially appropriate.
