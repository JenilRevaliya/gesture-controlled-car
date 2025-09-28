# Real-Time Gesture Controlled RC Car 🖐️🚗💨

**A robust, real-time RC car that is controlled wirelessly by hand gestures through a webcam, featuring a failsafe obstacle avoidance system and a premium Python UI.**



[![Python Version](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Arduino](https://img.shields.io/badge/Platform-Arduino-00979D.svg)](https://www.arduino.cc/)

This project combines computer vision, robotics, and wireless communication to create an intuitive and responsive control system. It is built on a stable communication protocol to prevent freezes and includes intelligent failsafes, making it a complete and polished system.

---
## 🚀 Key Features

-   **Real-Time Gesture Control:** Utilizes Python with **OpenCV** and **MediaPipe** for accurate, low-latency hand tracking and gesture recognition.
-   **Robust Wireless Link:** Employs a synchronized **"Token Protocol"** between Python and Arduino via Bluetooth, eliminating data collisions and random disconnects.
-   **Failsafe Obstacle Avoidance:** An onboard **ultrasonic sensor** automatically overrides forward commands to prevent collisions, while still allowing the user to reverse and steer away.
-   **Premium Control Deck UI:** A clean, modern user interface built with **PyQt5** provides a live camera feed, dynamic status indicators, speed controls, and an event log.
-   **Self-Healing Connection:** The Python client automatically detects disconnects and attempts to reconnect to the car, ensuring a resilient user experience.
-   **Stable Hardware Foundation:** The Arduino code is built to be non-blocking and uses the board's **Hardware Serial** for maximum stability.

---
## 🛠️ Tech Stack

| Category | Technology |
| :--- | :--- |
| **Microcontroller** | Arduino UNO |
| **Onboard Logic** | C++ (Arduino) |
| **Computer Vision & UI** | Python 3.11+ |
| **Python Libraries** | `opencv-python`, `mediapipe`, `pyserial`, `pyqt5` |
| **GUI Framework** | PyQt5 |
| **Wireless Protocol** | Bluetooth (Serial Port Profile) |

---
## 🔌 Hardware & Wiring

| Component | Quantity | Wiring / Connection |
| :--- | :--- | :--- |
| Arduino UNO | 1 | The central controller. |
| L298N Motor Driver | 1 | Pins `5, 6, 8, 9, 10, 11` for motor control. |
| HC-05 Bluetooth Module | 1 | **Pins 0 (RX) & 1 (TX)** for stable Hardware Serial. |
| HC-SR04 Ultrasonic Sensor | 1 | **Pins 2 (Echo) & 3 (Trig)** for failsafe. |
| DC Geared Motors & Chassis | 1 set | The car's body and propulsion system. |
| 7.4V Battery Pack | 1 | Powers **both** the L298N and the Arduino's `VIN` pin. |
| Jumper Wires | - | **Crucial:** A **common ground** between the battery, Arduino, and L298N. |
| Computer with Webcam | 1 | To run the Python control script. |

---
## ⚙️ Setup and Installation

### 1. Arduino
1.  Wire the components as described in the table above.
2.  Open the final Arduino sketch (`/arduino_code/Gesture_Car_Failsafe.ino`).
3.  Upload the sketch to your Arduino UNO. **Remember to disconnect the wires from pins 0 and 1 during the upload.**

### 2. Python
This project uses a Python virtual environment (`venv`) for clean dependency management.

1.  **Navigate to the project directory** and create a virtual environment:
    ```bash
    # On macOS or Linux
    python3.11 -m venv venv
    
    # On Windows
    python -m venv venv
    ```

2.  **Activate the environment:**
    ```bash
    # On macOS or Linux
    source venv/bin/activate
    
    # On Windows
    .\venv\Scripts\activate
    ```

3.  **Install the required libraries** from the `requirements.txt` file:
    ```bash
    pip install -r requirements.txt
    ```
---

## 🕹️ How to Run

1.  Power on the fully-wired RC car from its 7.4V battery pack.
2.  Pair your computer with the "HC-05" Bluetooth module in your system's Bluetooth settings.
3.  Find your Bluetooth serial port name (e.g., `COM11` on Windows, or run `ls /dev/cu.*` on a Mac to find a name like `/dev/cu.HC-05-DevB`).
4.  Update the `ARDUINO_PORT` variable at the top of the Python script with this name.
5.  With your `venv` activated, run the Python script from your terminal:
    ```bash
    python python_ui/gesture_controller.py
    ```
6.  Click the **"CONNECT"** button. The UI will establish a link, and you can begin controlling the car with your hand gestures!
