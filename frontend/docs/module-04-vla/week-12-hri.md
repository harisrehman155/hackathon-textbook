---
sidebar_position: 2
title: "Week 12: Human-Robot Interaction"
---

# Human-Robot Interaction

Building a robot that can walk and grasp is an engineering achievement. Building a robot that humans actually want to work alongside is a design challenge of an entirely different nature. **Human-Robot Interaction (HRI)** is the interdisciplinary field concerned with understanding, designing, and evaluating robotic systems intended for use with or by humans. This chapter covers the principles, safety standards, perception pipelines, and ethical considerations that shape how humanoid robots interact with people.

## Design Principles for Natural Interaction

Effective HRI follows principles rooted in cognitive science and interaction design:

- **Legibility** -- A robot's actions should be easy for a human to interpret. If a robot reaches for a mug, its trajectory should clearly communicate intent before the hand arrives.
- **Predictability** -- Humans should be able to anticipate what the robot will do next. Sudden, unexplained movements erode trust.
- **Transparency** -- The robot should communicate its internal state (what it perceives, what it plans to do, and its confidence level).
- **Adaptability** -- The system should adjust its behavior based on the human's expertise, preferences, and current emotional state.

These principles are not optional polish applied after the control system is built. They must be integral to the robot's planning and execution architecture from the start.

## Multi-Modal Interaction

Humans communicate through multiple channels simultaneously -- words, tone of voice, facial expressions, gestures, gaze direction, and body posture. A humanoid robot designed for rich interaction must perceive and respond across several of these modalities:

| Modality | Sensing Technology | Robot Response Channel |
|---|---|---|
| Speech | Microphone arrays, ASR (Whisper) | Synthesized speech (TTS) |
| Gesture | Depth cameras, pose estimation | Arm/hand gestures |
| Gaze | Eye tracking, head pose estimation | Head/eye pan-tilt |
| Body language | Skeleton tracking (full-body pose) | Posture adjustment, proxemics |
| Facial expression | RGB cameras, AU detection | LED displays or articulated face |

Fusing these modalities is non-trivial. A person who says "yes" while shaking their head is sending conflicting signals. Robust multi-modal fusion requires temporal alignment, confidence weighting, and contextual disambiguation.

## Safety in Human-Robot Interaction

When a 70 kg humanoid robot shares a workspace with humans, safety is not a feature -- it is a prerequisite.

### Standards and Regulations

**ISO 10218-1/2** defines safety requirements for industrial robots. **ISO/TS 15066** extends these to collaborative robots (cobots) that operate without full physical separation from humans. Key safety strategies include:

- **Safety-rated monitored stop** -- the robot halts when a human enters the collaborative workspace.
- **Hand guiding** -- a human physically moves the robot, which remains in a compliant, low-force mode.
- **Speed and separation monitoring** -- the robot dynamically adjusts its speed based on proximity to humans.
- **Power and force limiting** -- motors are mechanically or electronically limited so that contact forces cannot cause injury. ISO/TS 15066 specifies maximum permissible pressures and forces for each body region (e.g., 150 N for the chest, 75 N for the face).

Humanoid robots present unique safety challenges beyond traditional cobots. Their human-like form factor can lead people to overestimate their awareness and underestimate their danger -- an effect known as the **automation complacency** problem.

## Social Robotics Principles

### Proxemics

The anthropologist Edward T. Hall identified four spatial zones in human interaction: intimate (0--45 cm), personal (45--120 cm), social (120--360 cm), and public (360+ cm). A humanoid robot must respect these zones contextually. Approaching a stranger at intimate distance to hand over a package is inappropriate. A robot assistant handing tools to a collaborator needs to enter personal space briefly and withdraw.

### Turn-Taking in Conversation

Natural conversation follows implicit turn-taking rules. Speakers signal the end of a turn through falling intonation, gaze shifts, and syntactic completion. A robot that interrupts humans or leaves unnaturally long pauses will feel unnatural. Modern conversational systems model turn-taking with voice activity detection combined with prosodic features and language model predictions about utterance completion.

## Gesture Recognition Pipeline

Computer vision enables a robot to understand human gestures in real-time. Libraries like **MediaPipe** (Google) and **OpenPose** (CMU) provide robust skeleton and hand landmark estimation.

### Example: Gesture Detection with MediaPipe

```python
import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

def classify_gesture(hand_landmarks) -> str:
    """
    Classify a hand gesture based on landmark positions.
    Uses fingertip-to-palm distances to determine open/closed fingers.
    """
    fingertip_ids = [
        mp_hands.HandLandmark.INDEX_FINGER_TIP,
        mp_hands.HandLandmark.MIDDLE_FINGER_TIP,
        mp_hands.HandLandmark.RING_FINGER_TIP,
        mp_hands.HandLandmark.PINKY_TIP,
    ]
    wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]

    # Count extended fingers by comparing fingertip y to MCP y
    extended = 0
    for tip_id in fingertip_ids:
        tip = hand_landmarks.landmark[tip_id]
        mcp = hand_landmarks.landmark[tip_id - 2]  # MCP is 2 indices before TIP
        if tip.y < mcp.y:  # In image coords, lower y = higher position
            extended += 1

    # Check thumb separately (x-axis comparison)
    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    thumb_mcp = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_CMC]
    if abs(thumb_tip.x - wrist.x) > abs(thumb_mcp.x - wrist.x):
        extended += 1

    if extended == 5:
        return "OPEN_HAND"    # Stop signal
    elif extended == 0:
        return "FIST"         # Grab / confirm
    elif extended == 1:
        return "POINTING"     # Direction command
    elif extended == 2:
        return "PEACE"        # Acknowledgment
    else:
        return "UNKNOWN"


def run_gesture_detection():
    """Main loop: capture frames, detect hands, classify gestures."""
    cap = cv2.VideoCapture(0)

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.5,
    ) as hands:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(rgb_frame)

            if results.multi_hand_landmarks:
                for hand_lm in results.multi_hand_landmarks:
                    gesture = classify_gesture(hand_lm)
                    mp_drawing.draw_landmarks(frame, hand_lm,
                                              mp_hands.HAND_CONNECTIONS)
                    # Display gesture label
                    cv2.putText(frame, gesture, (10, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)

            cv2.imshow("Gesture Detection", frame)
            if cv2.waitKey(5) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run_gesture_detection()
```

This pipeline runs at 30+ FPS on modern hardware and provides a foundation for gesture-based robot commands. In a production system, you would map recognized gestures to ROS 2 action goals -- for example, `OPEN_HAND` triggers an emergency stop, `POINTING` initiates navigation toward the pointed direction, and `FIST` confirms an action.

## Emotion Recognition and Response

Humanoid robots can use facial expression analysis to estimate a person's emotional state and respond appropriately. Systems like **AffectNet** or **FER+** classify expressions into categories (happy, sad, angry, surprised, neutral). The robot's response should be proportional and contextually appropriate -- a warehouse robot does not need to console a sad worker, but it should recognize frustration and offer to slow down or repeat instructions.

Critically, emotion recognition systems have well-documented biases across demographics. Any deployment must be validated for fairness and should never make consequential decisions based solely on inferred emotion.

## Ethical Considerations in Humanoid Robotics

Humanoid robots raise ethical questions that other machines do not:

- **Deception risk** -- A human-shaped robot may cause people to attribute consciousness, emotions, or moral status where none exists. This is especially concerning with vulnerable populations (children, elderly).
- **Labor displacement** -- Humanoids designed to replace human workers in warehouses, retail, and caregiving raise urgent questions about economic transition.
- **Surveillance potential** -- A robot with cameras, microphones, and mobility is a potent surveillance platform. Data collection policies must be transparent and consent-based.
- **Accountability** -- When a humanoid robot causes harm, the chain of responsibility (manufacturer, operator, software developer, AI model provider) is complex and legally unsettled.

These are not distant concerns. As humanoid robots move from research labs to warehouses and homes, the HRI community must ensure that technical capability does not outpace ethical guardrails.

In the next chapter, we will bring together perception, language, and action -- exploring how conversational AI turns spoken commands into physical robot behavior, and how the capstone project integrates everything from this course.
