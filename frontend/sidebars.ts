import type {SidebarsConfig} from '@docusaurus/plugin-content-docs';

const sidebars: SidebarsConfig = {
  bookSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Module 1: The Robotic Nervous System (ROS 2)',
      items: [
        'module-01-ros2/week-01-intro-physical-ai',
        'module-01-ros2/week-02-sensors-actuators',
        'module-01-ros2/week-03-ros2-fundamentals',
        'module-01-ros2/week-04-ros2-communication',
        'module-01-ros2/week-05-ros2-packages',
      ],
    },
    {
      type: 'category',
      label: 'Module 2: The Digital Twin (Simulation)',
      items: [
        'module-02-simulation/week-06-gazebo-sim',
        'module-02-simulation/week-07-urdf-sensors',
      ],
    },
    {
      type: 'category',
      label: 'Module 3: The AI-Robot Brain (NVIDIA Isaac)',
      items: [
        'module-03-nvidia-isaac/week-08-isaac-sim',
        'module-03-nvidia-isaac/week-09-isaac-ros',
        'module-03-nvidia-isaac/week-10-sim-to-real',
      ],
    },
    {
      type: 'category',
      label: 'Module 4: Vision-Language-Action (VLA)',
      items: [
        'module-04-vla/week-11-humanoid-kinematics',
        'module-04-vla/week-12-hri',
        'module-04-vla/week-13-conversational-robotics',
      ],
    },
  ],
};

export default sidebars;
