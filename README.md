# Gesture-Controlled Autonomous Vehicle with ROS 2

A ROS 2 system for autonomous vehicle navigation in dynamic roadwork scenarios. A human traffic controller's arm gestures are captured in real time by an XIAO ESP32-S3 camera, classified using OpenCV and MediaPipe, and translated into movement commands for a simulated (Gazebo) or physical robot vehicle.

MSc project — Critical Computer Systems Engineering, ISEP, 2025.

---

## System Architecture

```
┌─────────────────────────┐
│   XIAO ESP32-S3 Sense   │  OV2640 camera → HTTP MJPEG stream
│   (xiao_camera sketch)  │  on port 80
└────────────┬────────────┘
             │  http://<ESP32_IP>  (or local webcam)
             ▼
┌─────────────────────────┐
│   robot_camera node     │  OpenCV captures frames
│   (Python / ROS 2)      │  MediaPipe detects body pose
│                         │  Arm angle logic → gesture command
│  publishes:             │
│    /image_raw           │  processed video with pose overlay
│    /atc/orders          │  geometry_msgs/Twist
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│  robot_translator node  │  Relays /atc/orders → /cmd_vel
│  (C++ / ROS 2)          │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│   Gazebo simulation     │  Receives /cmd_vel, drives robot
│   (robot_main URDF)     │
└─────────────────────────┘
```

---

## Repository Structure

```
.
├── xiao_camera/               # ESP32-S3 firmware (Arduino)
│   ├── xiao_camera.ino        # WiFi init + camera web server entry point
│   ├── camera.h               # OV2640 GPIO pin definitions
│   ├── functions.cpp          # HTTP MJPEG streaming server
│   └── partitions.csv         # ESP32 flash partition layout
│
└── ros/                       # ROS 2 workspace
    └── src/
        ├── robot_main/        # Robot description + launch files
        │   ├── urdf/          # URDF + STL mesh (Cybertruck-styled chassis)
        │   ├── launch/        # robot.launch.py, simulation.launch.py
        │   └── config/        # Rviz2 configuration
        │
        ├── robot_camera/      # Gesture recognition node (Python)
        │   └── robot_camera/
        │       ├── main.py              # ROS 2 node: capture → detect → publish
        │       └── submodules/
        │           └── helper.py        # Pose angle math + gesture logic
        │
        └── robot_translator/  # Command relay node (C++)
            └── src/
                └── translator_node.cpp  # /atc/orders → /cmd_vel
```

---

## Hardware

| Component | Details |
|-----------|---------|
| Seeed XIAO ESP32-S3 Sense | OV2640 camera, 8 MB PSRAM |
| Robot chassis (optional) | Two-wheel differential drive + caster |

The system runs fully in Gazebo simulation without any physical hardware.

---

## Software Prerequisites

- **OS:** Ubuntu 20.04
- **ROS 2:** Foxy Fitzroy — [installation guide](https://docs.ros.org/en/foxy/Installation.html)
- **Gazebo:** Compatible version included with ROS 2 Foxy desktop install
- **Python 3** packages:
  ```bash
  pip install opencv-python mediapipe
  ```
- **Arduino IDE** (for flashing the ESP32 firmware)
  - Board support: ESP32 by Espressif ([installation guide](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html))

---

## Setup

### 1. xiao_camera (ESP32-S3 firmware)

1. Open `xiao_camera/xiao_camera.ino` in Arduino IDE.
2. Replace the placeholders with your network credentials:
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```
3. Select board: **XIAO_ESP32S3** — port 80 is used by default.
4. Flash. Open Serial Monitor (115200 baud) to read the assigned IP address:
   ```
   WiFi connected
   Camera Ready! Use 'http://192.168.x.xxx' to connect
   ```
5. Open that URL in a browser to verify the stream before proceeding.

### 2. ROS 2 workspace

```bash
cd ros
colcon build
source install/setup.bash
```

---

## Running

### Gazebo simulation only (no camera required)

Launches robot_main with Gazebo, spawns the robot in `obstacles.world`, and starts teleop keyboard control:

```bash
cd ros
source install/setup.bash
ros2 launch robot_main simulation.launch.py
```

### Full pipeline with gesture control

**Terminal 1** — start the simulation:
```bash
source install/setup.bash
ros2 launch robot_main simulation.launch.py
```

**Terminal 2** — start the gesture recognition node:
```bash
source install/setup.bash

# Option A: local webcam
ros2 run robot_camera camera_node --source 0

# Option B: ESP32 IP camera (replace with your device's IP)
ros2 run robot_camera camera_node --source http://192.168.x.xxx
```

**Terminal 3 (optional)** — view the processed video feed with pose overlay:
```bash
source install/setup.bash
ros2 run rqt_image_view rqt_image_view
# Select topic: /image_raw
```

The `robot_translator` node is launched automatically and bridges `/atc/orders` → `/cmd_vel`.

### Visualise robot model in Rviz2

```bash
source install/setup.bash
ros2 launch robot_main robot.launch.py
rviz2 -d src/robot_main/config/view_robot.rviz
```

---

## Gesture Control Logic

The camera node detects the human body using MediaPipe Pose and computes the angle at each shoulder (vertical reference → shoulder → elbow) and elbow (shoulder → elbow → wrist) joint.

| Gesture | Left shoulder | Left elbow | Right shoulder | Right elbow | Command |
|---------|--------------|-----------|---------------|------------|---------|
| Both arms bent down | ~90° (±40°) | < 120° | ~90° (±40°) | < 120° | `GO_AHEAD` |
| Left arm bent, right extended | ~90° (±40°) | < 120° | ~90° (±40°) | ~180° (±30°) | `GO_LEFT` |
| Left arm extended, right bent | ~90° (±40°) | ~180° (±30°) | ~90° (±40°) | < 120° | `GO_RIGHT` |
| Any other pose | — | — | — | — | `STOP` |

Angle tolerances: shoulder ±40°, elbow ±30°.

Commands are published as `geometry_msgs/Twist` on the `/atc/orders` topic and relayed to `/cmd_vel` by the `robot_translator` node.

---

## ROS 2 Topics

| Topic | Type | Publisher | Subscriber |
|-------|------|-----------|------------|
| `/image_raw` | `sensor_msgs/Image` | robot_camera | rqt_image_view |
| `/atc/orders` | `geometry_msgs/Twist` | robot_camera | robot_translator |
| `/cmd_vel` | `geometry_msgs/Twist` | robot_translator | Gazebo / robot |
| `/robot_description` | `std_msgs/String` | robot_state_publisher | Gazebo, Rviz2 |

---

## Acknowledgements

MSc in Critical Computer Systems Engineering — Polytechnic of Porto, School of Engineering (ISEP), 2025.

Developed in collaboration with Alexander and João Tiago.
