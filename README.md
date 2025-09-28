# Gesture-Controlled Bluetooth Car 🚗💨

A real-time robotics project that allows a user to control an RC car through hand gestures captured by a webcam. The system uses Python for computer vision and an Arduino UNO for motor control, communicating wirelessly via Bluetooth.

![A screenshot of the project's user interface](assets/demo_screenshot.jpg)

Developed as the core technology for a school science fair project, this system was presented by my sister’s team and successfully secured **First Prize 🏆**. While I was the sole designer and developer of the hardware and software, the prize certificate was awarded to the presenting team.

---

## 🚀 Features

-   **Real-Time Gesture Recognition:** Uses OpenCV in Python to identify hand gestures from a live webcam feed.
-   **Wireless Control:** Transmits commands from the computer to the car using an HC-05 Bluetooth module.
-   **Arduino-Powered:** An Arduino UNO serves as the onboard brain of the car, controlling the motors with an L293D driver.
-   **Intuitive & Responsive:** Low latency between gesture and car movement for a smooth user experience.

---

## 🛠️ Tech Stack

-   **Hardware:** Arduino UNO, HC-05 Bluetooth Module, L293D Motor Driver, DC Motors, Chassis.
-   **Software:** Python 3.8+, Arduino IDE.
-   **Python Libraries:** `opencv-python`, `numpy`, `pyserial`.
-   **Arduino Libraries:** `SoftwareSerial.h`, `AFMotor.h`.

---

## 🔌 Hardware Requirements

| Component | Quantity | Purpose |
| :--- | :--- | :--- |
| Arduino UNO | 1 | Main microcontroller |
| L293D Motor Driver | 1 | Controls DC motors |
| HC-05 Bluetooth Module| 1 | Wireless communication |
| DC Geared Motors | 2 or 4 | Propulsion |
| RC Car Chassis | 1 | Base frame |
| Battery Pack | 1 | Powering Arduino & motors (e.g., 7.4V Li-ion) |
| Webcam | 1 | Gesture input |

---

## ⚙️ Setup and Installation

### 1. Arduino Setup
1.  Connect the L293D motor driver, HC-05 module, and motors to the Arduino UNO as per the wiring diagram or comments in the code.
2.  Open the `/arduino_code/arduino_car_control.ino` file in the Arduino IDE.
3.  Upload the sketch to your Arduino UNO.

### 2. Python Setup
This project uses a Python virtual environment (`venv`) for clean dependency management.

1.  Navigate to the project's root directory in your terminal and create a virtual environment:
    ```bash
    python -m venv venv
    ```

2.  Activate the environment:
    ```bash
    # On Windows
    .\venv\Scripts\activate
    
    # On macOS/Linux
    source venv/bin/activate
    ```

3.  Install the required libraries from the `requirements.txt` file:
    ```bash
    pip install -r requirements.txt
    ```
---

## 🕹️ How to Run

1.  Power on the Arduino-controlled car. The HC-05 Bluetooth module's LED should start blinking.
2.  Pair your computer with the HC-05 module via your system's Bluetooth settings.
3.  Note the serial port (e.g., `COM3` on Windows, `/dev/tty.HC-05-DevB` on macOS).
4.  Update the port name in the `/python_code/gesture_controller.py` script.
5.  With your `venv` activated, run the Python script:
    ```bash
    python python_code/gesture_controller.py
    ```
6.  The webcam feed will appear. Show your hand to the camera to start controlling the car!

---

## 🖼️ Gallery

The project was a great success at the science fair!

| First Prize Trophy | Award Certificate |
| :---: | :---: |
| ![The first prize trophy](assets/trophy.jpg) | ![The award certificate](assets/certificate.jpg) | ![The Demo Video of the Science Fair Project](assets/demo_video.mp4) |
