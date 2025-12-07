# Autonomous Mobile Manipulator (ROS 2 Jazzy)

This project demonstrates an autonomous differential drive robot capability using **ROS 2 Jazzy** and **Gazebo Harmonic**. The robot performs lane keeping and obstacle avoidance tasks using a fusion of Odometry and Lidar data.

## 🚀 Project Overview

The project is divided into two main phases:
1.  **Phase 1: Lane Keeping & Stop:** The robot follows a straight lane using a camera (Computer Vision) and stops automatically upon detecting a green finish line.
2.  **Phase 2: Obstacle Avoidance:** The robot navigates a two-lane track, detecting obstacles using Lidar, and autonomously switches lanes to avoid collisions using a Zone-Based Logic controller.

## 🛠️ Tech Stack

* **OS:** Ubuntu 24.04 (Noble Numbat)
* **Framework:** ROS 2 Jazzy Jalisco
* **Simulation:** Gazebo Harmonic
* **Languages:** Python, XML (URDF/SDF)
* **Libraries:** OpenCV, rclpy, numpy

## 📂 Installation

1.  **Clone the repository:**
    ```bash
    cd ~/ros2_ws/src
    git clone <YOUR_REPO_URL_HERE>
    ```

2.  **Build the package:**
    ```bash
    cd ~/ros2_ws
    colcon build --symlink-install
    source install/setup.bash
    ```

## 🎮 Usage

### Phase 1: Lane Keeping
To run the lane-keeping mission:
```bash
# Terminal 1: Launch Simulation
ros2 launch autonomous_robot phase1.launch.py

# Terminal 2: Run Controller
ros2 run autonomous_robot phase1

###phase2: obstacles avoidance

# Terminal 1: Launch Simulation
ros2 launch autonomous_robot phase2.launch.py

# Terminal 2: Run Controller
ros2 run autonomous_robot phase2



