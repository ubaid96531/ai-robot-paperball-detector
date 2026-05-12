# AI Robot Paperball Detector

An autonomous robot system that detects and tracks paperballs using computer vision and explores its environment using ultrasonic sensors.

**Authors: M.Sameer Saadi, Ubaid Ur Rehman**

## Overview

This project consists of two main components:
1. **Vision System** - Uses YOLO computer vision to detect paperballs via phone camera
2. **Robot Controller** - Runs on Raspberry Pi to control motors and navigate with obstacle avoidance

## Features

- 🎯 **Paperball Detection**: YOLO-based computer vision for accurate paperball detection
- 🤖 **Autonomous Navigation**: Grid-based exploration with obstacle avoidance
- 📡 **Wireless Communication**: UDP socket communication between vision system and robot
- 🗺️ **Real-time Mapping**: 2D grid map showing robot position and exploration progress
- 📱 **Mobile Camera**: Uses DroidCam app to stream phone camera to computer

## Hardware Requirements

### Robot Controller (Raspberry Pi)
- Raspberry Pi (3B+ or newer)
- Motor driver (L298N)
- 2x DC motors with wheels
- Ultrasonic sensor (HC-SR04)
- Jumper wires and chassis

### Vision System (Computer/Laptop)
- Computer with Python 3.8+
- Smartphone with DroidCam app installed

## Software Requirements

### Python Packages
```bash
pip install ultralytics opencv-python numpy
```

### Raspberry Pi Packages
```bash
pip install RPi.GPIO
```

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/ai-robot-paperball-detector.git
cd ai-robot-paperball-detector
```

2. Download the trained YOLO model:
   - `best.pt` - Main detection model (already included)

3. Set up DroidCam:
   - Install DroidCam app on your smartphone
   - Start the server and note the IP address

## Configuration

### Vision System (`vision_system.py`)
Update these variables with your actual values:
```python
PI_IP = "YOUR_PI_IP_ADDRESS"  # Your Raspberry Pi's IP
DROIDCAM_URL = "http://YOUR_PHONE_IP:4747/video"  # Your phone's DroidCam URL
```

### Robot Controller (`pi_listener.py`)
Configure GPIO pins based on your wiring:
```python
IN1 = 17  # Motor A input 1
IN2 = 27  # Motor A input 2
IN3 = 22  # Motor B input 1
IN4 = 23  # Motor B input 2
ENA = 18  # Motor A enable
ENB = 24  # Motor B enable
TRIG = 5  # Ultrasonic trigger
ECHO = 6  # Ultrasonic echo
```

## Usage

1. **Start the Robot Controller** (on Raspberry Pi):
```bash
python pi_listener.py
```

2. **Start the Vision System** (on computer):
```bash
python vision_system.py
```

3. The robot will begin exploring its environment. When a paperball is detected:
   - The vision system sends an alert to the robot
   - Robot stops and performs a 420° spin
   - Exploration continues

## How It Works

### Vision System
- Captures video stream from DroidCam
- Runs YOLO model every 2nd frame for performance
- Detects paperballs with confidence threshold of 0.45
- Uses confirmation buffer to reduce false positives
- Sends UDP alerts when paperball is confirmed

### Robot Controller
- Creates 21x21 grid map for navigation
- Explores environment using forward movement
- Uses ultrasonic sensor for obstacle detection (30cm range)
- Marks visited cells and obstacles on map
- Performs celebration spin when paperball is found

## Model Training

The YOLO model was trained using the dataset in `Paperball detection.yolo26/`:
- Single class: `paperball`
- Training images and configurations included
- Model file: `best.pt`

## Troubleshooting

### Common Issues

1. **DroidCam Connection Failed**
   - Check that DroidCam is running on your phone
   - Verify the IP address and port
   - Ensure both devices are on the same WiFi network

2. **Robot Not Responding**
   - Check network connectivity between devices
   - Verify IP addresses in configuration
   - Check that ports 5005/5006 are not blocked

3. **Model Not Loading**
   - Ensure `best.pt` file exists in the project directory
   - Check ultralytics installation: `pip install ultralytics`

4. **GPIO Errors**
   - Run as root: `sudo python pi_listener.py`
   - Check GPIO pin connections
   - Verify BCM numbering matches your wiring

## Network Configuration

The system uses UDP sockets for communication:
- **Port 5005**: Computer → Robot (detection alerts)
- **Port 5006**: Robot → Computer (status replies)

## License

This project is open source. Feel free to modify and distribute.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## Acknowledgments

- YOLOv8 for object detection
- OpenCV for computer vision
- Raspberry Pi Foundation for GPIO library
- DroidCam for mobile camera streaming
