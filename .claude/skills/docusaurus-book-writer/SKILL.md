# Docusaurus Book Writer

## Description
A specialized skill for writing educational textbook chapters in Docusaurus MDX format for the Physical AI & Humanoid Robotics course. Generates well-structured, condensed chapters with proper frontmatter, code examples, and embedded component patterns.

## When to Use
- When creating new chapter content for the textbook
- When updating or expanding existing chapters
- When adding new sections or modules to the book
- When ensuring consistent chapter formatting across the textbook

## Chapter Template

Every chapter must follow this MDX structure:

```mdx
---
sidebar_position: <number>
title: "Week <N>: <Chapter Title>"
---

# <Chapter Title>

<Introduction paragraph - 2-3 sentences setting context>

## <Section 1: Core Concept>

<Educational content with clear explanations>

```python
# Code examples where applicable
```

## <Section 2: Technical Details>

<Deeper technical content>

## <Section 3: Practical Application>

<Hands-on examples, workflows, or exercises>

## Summary

<Key takeaways as bullet points>
```

## Module Structure

The textbook has 4 modules with 13 chapters total:

### Module 1: The Robotic Nervous System (ROS 2) — Weeks 1-5
- Week 1: Introduction to Physical AI
- Week 2: Sensors and Actuators
- Week 3: ROS 2 Fundamentals
- Week 4: ROS 2 Communication Patterns
- Week 5: Building ROS 2 Packages

### Module 2: The Digital Twin (Simulation) — Weeks 6-7
- Week 6: Robot Simulation with Gazebo
- Week 7: URDF and Sensor Simulation

### Module 3: The AI-Robot Brain (NVIDIA Isaac) — Weeks 8-10
- Week 8: NVIDIA Isaac Sim
- Week 9: Isaac ROS and Navigation
- Week 10: Sim-to-Real Transfer

### Module 4: Vision-Language-Action (VLA) — Weeks 11-13
- Week 11: Humanoid Robot Kinematics
- Week 12: Human-Robot Interaction
- Week 13: Conversational Robotics and the Capstone

## Content Guidelines

1. **Length**: 500-1000 words per chapter (condensed format)
2. **Audience**: University students with Python experience
3. **Code examples**: Include Python (rclpy, OpenAI), bash, XML (URDF), YAML where relevant
4. **Technical accuracy**: Reference real tools (ROS 2 Humble, Gazebo, Isaac Sim, Nav2)
5. **Progression**: Each chapter builds on previous concepts
6. **Practical focus**: Include runnable commands and code snippets

## Frontmatter Schema

```yaml
sidebar_position: number  # Order within the module
title: string             # "Week N: Chapter Title" format
```

## File Naming Convention

Files are named: `week-<NN>-<slug>.md`
- Example: `week-03-ros2-fundamentals.md`
- Placed in module directories: `docs/module-01-ros2/`, etc.
