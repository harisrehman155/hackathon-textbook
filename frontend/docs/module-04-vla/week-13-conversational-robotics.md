---
sidebar_position: 3
title: "Week 13: Conversational Robotics and the Capstone"
---

# Conversational Robotics and the Capstone

The final chapter of this course brings together everything we have built -- ROS 2 middleware, simulation, perception, kinematics, and human-robot interaction -- into a unified system where a human speaks a natural-language command and a humanoid robot executes it in the physical world. This is the frontier of **conversational robotics**: robots that understand not just words, but intent, context, and the physical actions required to fulfill a request.

## The Voice-to-Action Pipeline

The core architecture of a conversational robot follows a pipeline that transforms sound waves into physical motion:

```
Microphone --> ASR (Whisper) --> LLM (Task Planning) --> ROS 2 Actions --> Robot
```

Each stage presents distinct engineering challenges.

### Stage 1: Speech Recognition with OpenAI Whisper

**Whisper** is an open-source automatic speech recognition (ASR) model from OpenAI, trained on 680,000 hours of multilingual audio. It converts raw audio into text with remarkable accuracy, even in noisy environments typical of factory floors or homes.

```bash
# Install Whisper
pip install openai-whisper

# Transcribe from command line
whisper audio_command.wav --model base --language en
```

For real-time robotics, we use Whisper in streaming mode or a faster variant like **Faster-Whisper** (built on CTranslate2), which achieves near-real-time transcription on edge hardware:

```bash
pip install faster-whisper
```

### Stage 2: Language Understanding and Task Planning

Raw transcription is not enough. The sentence "Clean the room" must be decomposed into a concrete sequence of robot-executable actions. This is where **Large Language Models (LLMs)** serve as cognitive planners.

The key insight is that an LLM can translate between the open-ended space of human language and the structured space of robot action primitives. Given a set of available actions (navigate, pick, place, open, scan), the LLM generates an ordered plan.

This approach was formalized in systems like **SayCan** (Google, 2022), which grounds LLM outputs in the robot's actual capabilities by scoring each proposed action with a learned affordance model. The LLM provides the "what makes sense to do," and the affordance model provides the "what is physically possible right now."

### Stage 3: ROS 2 Action Execution

Each step in the LLM-generated plan maps to a **ROS 2 action**. Actions are the appropriate ROS 2 communication pattern here because they support long-running tasks with feedback and cancellation -- essential for physical operations that take seconds or minutes.

```python
# Example: ROS 2 action client for navigation
import rclpy
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped

class NavigationClient:
    def __init__(self, node):
        self.client = ActionClient(node, NavigateToPose, 'navigate_to_pose')

    def go_to(self, x: float, y: float, yaw: float = 0.0):
        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = 'map'
        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        goal.pose.pose.orientation.z = np.sin(yaw / 2)
        goal.pose.pose.orientation.w = np.cos(yaw / 2)

        self.client.wait_for_server()
        return self.client.send_goal_async(goal)
```

## Complete Voice-to-Action Example

The following example demonstrates a simplified but functional voice-to-action pipeline that ties all three stages together:

```python
"""
Simplified Voice-to-Action pipeline for a humanoid robot.
Integrates Whisper (ASR), an LLM (task planner), and ROS 2 actions.
"""
import json
import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel
from openai import OpenAI

# --- Stage 1: Speech Recognition ---

SAMPLE_RATE = 16000
RECORD_SECONDS = 5

def record_audio(duration: float = RECORD_SECONDS) -> np.ndarray:
    """Record audio from microphone."""
    print(f"Listening for {duration} seconds...")
    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
    )
    sd.wait()
    return audio.flatten()


def transcribe(audio: np.ndarray) -> str:
    """Transcribe audio to text using Faster-Whisper."""
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio, language="en")
    text = " ".join(segment.text for segment in segments).strip()
    print(f"[ASR] Heard: '{text}'")
    return text


# --- Stage 2: LLM Task Planning ---

SYSTEM_PROMPT = """You are a robot task planner. Given a natural language command,
output a JSON list of action steps. Each step has:
  - "action": one of [navigate, pick, place, scan, speak, wait]
  - "parameters": dict of action-specific parameters

Available locations: kitchen, living_room, bedroom, charging_station
Available objects: cup, bottle, book, remote, plate

Example:
User: "Bring me the cup from the kitchen"
Output:
[
  {"action": "navigate", "parameters": {"target": "kitchen"}},
  {"action": "scan", "parameters": {"object": "cup"}},
  {"action": "pick", "parameters": {"object": "cup"}},
  {"action": "navigate", "parameters": {"target": "living_room"}},
  {"action": "place", "parameters": {"object": "cup", "location": "table"}},
  {"action": "speak", "parameters": {"text": "Here is your cup."}}
]

Respond ONLY with valid JSON. No explanation."""


def plan_actions(command: str) -> list[dict]:
    """Use an LLM to decompose a command into robot action steps."""
    client = OpenAI()  # Uses OPENAI_API_KEY from environment

    response = client.chat.completions.create(
        model="gpt-4o",
        temperature=0.0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": command},
        ],
    )

    plan_text = response.choices[0].message.content.strip()
    plan = json.loads(plan_text)
    print(f"[Planner] Generated {len(plan)} steps:")
    for i, step in enumerate(plan):
        print(f"  Step {i+1}: {step['action']}({step['parameters']})")
    return plan


# --- Stage 3: ROS 2 Action Dispatch ---

# Location coordinates in the map frame
LOCATION_COORDS = {
    "kitchen":          (3.5, 1.2),
    "living_room":      (0.0, 0.0),
    "bedroom":          (-2.0, 3.0),
    "charging_station": (-1.0, -1.0),
}


def execute_plan(plan: list[dict]):
    """
    Execute each action step via ROS 2 interfaces.
    In production, each action call would be a ROS 2 action client.
    """
    for i, step in enumerate(plan):
        action = step["action"]
        params = step["parameters"]

        if action == "navigate":
            coords = LOCATION_COORDS.get(params["target"], (0.0, 0.0))
            print(f"[Execute] Navigating to {params['target']} at {coords}")
            # nav_client.go_to(coords[0], coords[1])  # ROS 2 action call

        elif action == "scan":
            print(f"[Execute] Scanning for '{params['object']}' using vision...")
            # Invoke object detection (YOLO, DETIC, etc.)

        elif action == "pick":
            print(f"[Execute] Picking up '{params['object']}'")
            # Invoke grasp planner and arm IK solver

        elif action == "place":
            print(f"[Execute] Placing '{params['object']}' at {params.get('location', 'default')}")
            # Arm motion planning to place position

        elif action == "speak":
            print(f"[Execute] Speaking: \"{params['text']}\"")
            # Text-to-speech output

        elif action == "wait":
            duration = params.get("seconds", 2)
            print(f"[Execute] Waiting {duration} seconds...")

        print(f"  --> Step {i+1} complete.")


# --- Main Pipeline ---

def voice_to_action():
    """Full pipeline: listen, understand, plan, execute."""
    audio = record_audio()
    command = transcribe(audio)

    if not command:
        print("No speech detected. Returning to idle.")
        return

    plan = plan_actions(command)
    execute_plan(plan)
    print("[Pipeline] All steps executed successfully.")


if __name__ == "__main__":
    voice_to_action()
```

## Vision-Language-Action Models

The pipeline above treats vision, language, and action as separate modules connected by interfaces. An emerging paradigm seeks to unify them into a single model.

**Vision-Language-Action (VLA) models** take raw sensor inputs (camera images, sometimes depth and proprioception) and language instructions as input, and directly output motor commands. Notable examples include:

- **RT-2** (Google DeepMind) -- a VLA model based on a vision-language model (PaLI-X) fine-tuned to output robot actions as text tokens. It can generalize to novel objects and instructions not seen during training.
- **Octo** -- an open-source generalist robot policy that consumes images and language goals, outputting continuous actions. It is designed to be fine-tuned on new robot embodiments with modest data.
- **Pi-0** (Physical Intelligence) -- a VLA foundation model trained on diverse robot data, targeting generalization across tasks and form factors.

The key advantage of VLA models is **emergent generalization**. Because they inherit the semantic understanding of their vision-language backbone, they can handle commands involving objects, spatial relationships, and goals they were never explicitly trained on. The command "move the green bottle to the left of the red bowl" requires understanding color, object identity, spatial relations, and the motor skills to execute -- all within a single forward pass.

## The Capstone Project

The capstone project for this course integrates every major topic into a single autonomous system. The objective: **build a humanoid robot that receives voice commands, plans a course of action, navigates an environment with obstacles, identifies target objects using computer vision, and manipulates them.**

### System Architecture

```
[Microphone] --> [Whisper ASR] --> [LLM Planner]
                                        |
                                   [Task Plan]
                                        |
                    +-------------------+-------------------+
                    |                   |                   |
              [Nav2 Stack]      [Vision Pipeline]    [MoveIt 2]
              Navigation        Object Detection     Arm Planning
              Obstacle Avoid.   Pose Estimation      Grasp Execution
                    |                   |                   |
                    +-------------------+-------------------+
                                        |
                                [ROS 2 Action Server]
                                        |
                                [Humanoid Hardware / Isaac Sim]
```

### Evaluation Criteria

The capstone is evaluated across five dimensions:

1. **Speech understanding** -- Does the robot correctly interpret at least 90% of test commands?
2. **Task planning** -- Does the LLM decompose commands into valid, complete action sequences?
3. **Navigation** -- Does the robot reach target locations while avoiding all obstacles?
4. **Object detection** -- Does the vision system correctly identify and localize target objects?
5. **Manipulation** -- Does the robot successfully grasp and place objects?

Students may implement the system in NVIDIA Isaac Sim or on physical hardware (Unitree G1, or comparable platform). The simulation path uses the same ROS 2 interfaces as real hardware, ensuring that skills transfer directly.

## Looking Forward

This course has taken you from the fundamentals of Physical AI and ROS 2, through simulation in Isaac Sim, to the kinematics, perception, and interaction systems that make humanoid robots functional. The field is moving rapidly. Foundation models for robotics, sim-to-real transfer at scale, and affordable humanoid hardware are converging to make general-purpose humanoid robots a near-term reality rather than a distant aspiration.

The engineers who understand both the physical systems (actuators, sensors, control loops) and the AI systems (perception, language, planning) will be the ones who build the next generation of machines that work alongside us. That is the skill set this course was designed to develop.
