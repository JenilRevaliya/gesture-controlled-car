import sys
import time
import cv2
import math
import mediapipe as mp
import serial
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTextEdit, QComboBox, QGroupBox, QGraphicsDropShadowEffect)
from PyQt5.QtGui import QImage, QPixmap, QFont, QColor, QPainter, QBrush
from PyQt5.QtCore import QThread, pyqtSignal, Qt, QTimer

# --- Configuration ---
CONFIRMATION_FRAMES = 3
ARDUINO_PORT = "COM11" # Or your Mac's "/dev/cu.*" port
RECONNECT_DELAY = 3000

# --- Gesture Recognizer ---
class HandGestureRecognizer:
    def __init__(self):
        self.mp_hands = mp.solutions.hands; self.hands = self.mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
        self.mp_draw = mp.solutions.drawing_utils; self.last_detected_gesture, self.confirmed_gesture, self.frame_counter = None, 'S', 0
    def get_stable_gesture(self, image_rgb):
        command, gesture_name = 'S', "STOP"; results = self.hands.process(image_rgb)
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            lm_list = [[lm.x * image_rgb.shape[1], lm.y * image_rgb.shape[0]] for lm in hand_landmarks.landmark]
            fingers_up = 0
            if lm_list[4][0] > lm_list[3][0]: fingers_up += 1
            for id in [8, 12, 16, 20]:
                if lm_list[id][1] < lm_list[id - 2][1]: fingers_up += 1
            p1, p2 = lm_list[0], lm_list[9]; angle = math.degrees(math.atan2(p1[1] - p2[1], p1[0] - p2[0]))
            orientation = "STRAIGHT"
            if 115 <= angle <= 165: orientation = "LEFT"
            elif 15 <= angle <= 45: orientation = "RIGHT"
            if fingers_up >= 4:
                if orientation == "LEFT": command, gesture_name = 'F', "TURN RIGHT"
                elif orientation == "RIGHT": command, gesture_name = 'B', "TURN LEFT"
                else: command, gesture_name = 'R', "FORWARD"
            elif fingers_up <= 1:
                if orientation == "LEFT": command, gesture_name = 'B', "REVERSE RIGHT"
                elif orientation == "RIGHT": command, gesture_name = 'F', "REVERSE LEFT"
                else: command, gesture_name = 'L', "BACKWARD"
            else: command, gesture_name = 'S', "STOP"
            self.mp_draw.draw_landmarks(image_rgb, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
        if command == self.last_detected_gesture: self.frame_counter += 1
        else: self.last_detected_gesture, self.frame_counter = command, 1
        if self.frame_counter >= CONFIRMATION_FRAMES: self.confirmed_gesture = command
        return self.confirmed_gesture, gesture_name, image_rgb

# --- Serial Worker ---
class SerialWorker(QThread):
    connection_status = pyqtSignal(bool, str)
    data_received = pyqtSignal(str)
    def __init__(self, port, baudrate):
        super().__init__(); self.port, self.baudrate = port, baudrate
        self.serial_port, self.running = None, True
    def run(self):
        try:
            self.serial_port = serial.Serial(self.port, self.baudrate, timeout=0.5)
            self.connection_status.emit(True, f"Connected to {self.port}")
            while self.running:
                if self.serial_port.in_waiting > 0:
                    try:
                        data = self.serial_port.read(self.serial_port.in_waiting).decode('ascii')
                        if data: self.data_received.emit(data)
                    except UnicodeDecodeError: pass
                self.msleep(10)
        except serial.SerialException as e: self.connection_status.emit(False, str(e))
        finally:
            if self.serial_port and self.serial_port.is_open: self.serial_port.close()
    def send(self, data):
        if self.serial_port and self.serial_port.is_open: self.serial_port.write(data.encode('ascii'))
    def stop(self): self.running = False

# --- Animated Status Indicator ---
class StatusIndicator(QWidget): # (code is unchanged)
    def __init__(self, parent=None):
        super().__init__(parent); self._status = "disconnected"; self._pulse = 0; self.setFixedSize(24, 24)
        self.pulse_timer = QTimer(self); self.pulse_timer.timeout.connect(self.animate); self.pulse_timer.start(50)
    def set_status(self, status): self._status = status; self.update()
    def animate(self): self._pulse = (self._pulse + 3) % 100; self.update()
    def paintEvent(self, event):
        painter = QPainter(self); painter.setRenderHint(QPainter.Antialiasing)
        colors = {"disconnected": "#DA373C", "connected": "#2ECC71", "reconnecting": "#F39C12"}
        color = QColor(colors.get(self._status, "#95a5a6"))
        if self._status in ["connected", "reconnecting"]:
            pulse_color = QColor(color); pulse_color.setAlphaF(1 - (self._pulse / 100.0))
            painter.setBrush(pulse_color); painter.setPen(Qt.NoPen); painter.drawEllipse(self.rect())
        painter.setBrush(QBrush(color)); painter.setPen(Qt.NoPen); painter.drawEllipse(self.rect().adjusted(5, 5, -5, -5))

# --- Main Application with New Premium UI ---
class GestureControlApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gesture Controlled Car | Control Deck"); self.setGeometry(100, 100, 1300, 750)
        
        # --- NEW PREMIUM STYLESHEET ---
        self.setStyleSheet("""
            QWidget { background-color: #1E2124; color: #DCDDDE; font-family: 'Segoe UI'; }
            QGroupBox {
                background-color: #282B30; border: 1px solid #36393F; border-radius: 8px;
                font-size: 12px; font-weight: bold; color: #78909C; margin-top: 10px;
            }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top center; padding: 0 10px; }
            QLabel#status_label { font-size: 55px; font-weight: 900; }
            QPushButton {
                background-color: #36393F; font-size: 14px; font-weight: bold; padding: 12px;
                border-radius: 8px; border: 1px solid #4E5D94;
            }
            QPushButton:hover { background-color: #40444B; }
            QPushButton:pressed { background-color: #4E5D94; }
            QPushButton:disabled { background-color: #282B30; color: #78909C; border: 1px solid #36393F; }
            QPushButton[speed_selected="true"] {
                background-color: #4E5D94; color: #FFFFFF; border: 1px solid #FFFFFF;
            }
            QComboBox, QTextEdit { background-color: #36393F; border: 1px solid #40444B; padding: 8px; border-radius: 4px; }
        """)

        # --- Layouts ---
        main_layout = QHBoxLayout(self); left_panel = QVBoxLayout(); right_panel = QVBoxLayout()
        self.camera_label = QLabel("Initializing Camera..."); self.camera_label.setAlignment(Qt.AlignCenter); self.camera_label.setMinimumSize(640, 480); self.camera_label.setStyleSheet("background-color:black; border-radius:8px;")
        self.status_label = QLabel(); self.status_label.setObjectName("status_label"); self.status_label.setAlignment(Qt.AlignCenter); self.status_label.setFont(QFont('Segoe UI', 60, QFont.Bold))
        left_panel.addWidget(self.camera_label); left_panel.addWidget(self.status_label)
        
        # --- Right Panel with New Buttons ---
        connection_group = QGroupBox("SYSTEM"); connection_layout = QVBoxLayout()
        status_hbox = QHBoxLayout(); self.status_indicator = StatusIndicator(); self.connection_status_label = QLabel(); self.connection_status_label.setFont(QFont("Segoe UI", 12))
        status_hbox.addWidget(self.status_indicator); status_hbox.addWidget(self.connection_status_label, 1)
        buttons_hbox = QHBoxLayout(); self.connect_button = QPushButton("🔌 Connect"); self.disconnect_button = QPushButton("🚫 Disconnect"); self.reconnect_button = QPushButton("🔄 Reconnect")
        buttons_hbox.addWidget(self.connect_button); buttons_hbox.addWidget(self.disconnect_button); buttons_hbox.addWidget(self.reconnect_button)
        connection_layout.addLayout(status_hbox); connection_layout.addLayout(buttons_hbox); connection_group.setLayout(connection_layout)

        speed_group = QGroupBox("SPEED CONTROL"); speed_layout = QHBoxLayout()
        self.slow_button = QPushButton("🚲 Slow"); self.medium_button = QPushButton("🚜 Medium"); self.fast_button = QPushButton("🚗 Fast"); self.superfast_button = QPushButton("🏎 Super Fast")
        self.speed_buttons = {'1': self.slow_button, '2': self.medium_button, '3': self.fast_button, '4': self.superfast_button}
        speed_layout.addWidget(self.slow_button); speed_layout.addWidget(self.medium_button); speed_layout.addWidget(self.fast_button); speed_layout.addWidget(self.superfast_button); speed_group.setLayout(speed_layout)

        camera_group = QGroupBox("CAMERA"); camera_layout = QVBoxLayout(); self.camera_combo = QComboBox()
        camera_layout.addWidget(self.camera_combo); camera_group.setLayout(camera_layout)
        debug_group = QGroupBox("EVENT LOG"); debug_layout = QVBoxLayout(); self.debug_console = QTextEdit(); self.debug_console.setReadOnly(True)
        debug_layout.addWidget(self.debug_console); debug_group.setLayout(debug_layout)
        self.exit_button = QPushButton("EXIT"); self.exit_button.setStyleSheet("background-color: #DA373C; border:none;")

        right_panel.addWidget(connection_group); right_panel.addWidget(speed_group); right_panel.addWidget(camera_group); right_panel.addWidget(debug_group); right_panel.addStretch(); right_panel.addWidget(self.exit_button)
        main_layout.addLayout(left_panel, 2); main_layout.addLayout(right_panel, 1)
        
        # --- State Machine and Connections ---
        self.recognizer = HandGestureRecognizer(); self.cap = None; self.serial_worker = None; self.latest_command = 'S'
        self.is_obstacle_flashing = False
        
        self.connect_button.clicked.connect(self.manual_connect); self.disconnect_button.clicked.connect(self.manual_disconnect)
        self.reconnect_button.clicked.connect(self.manual_reconnect); self.exit_button.clicked.connect(self.close)
        self.camera_combo.currentIndexChanged.connect(self.change_camera)
        for speed_char, button in self.speed_buttons.items(): button.clicked.connect(lambda _, sc=speed_char: self.set_speed(sc))

        self.reconnect_timer = QTimer(self); self.reconnect_timer.setSingleShot(True); self.reconnect_timer.timeout.connect(self.connect_to_device)
        self.video_timer = QTimer(self); self.video_timer.timeout.connect(self.update_frame); self.video_timer.start(33)
        self.obstacle_flash_timer = QTimer(self); self.obstacle_flash_timer.timeout.connect(self.toggle_obstacle_warning)
        
        self.populate_cameras(); self.change_camera(0); self.update_ui_state("disconnected")

    def update_ui_state(self, state):
        self.state = state; self.status_indicator.set_status(state)
        self.connect_button.setEnabled(state == "disconnected"); self.disconnect_button.setEnabled(state != "disconnected"); self.reconnect_button.setEnabled(state != "disconnected")
        self.status_label.setText(state.upper().replace("_", " ")); self.connection_status_label.setText(state.replace("_", " ").title())
        colors = {"disconnected": "#DA373C", "connected": "#2ECC71", "reconnecting": "#F39C12"}
        color = QColor(colors.get(state, "#CFD8DC")); self.status_label.setStyleSheet(f"color: {color.name()};")
        self.status_label.setGraphicsEffect(None)
    
    def manual_connect(self): self.reconnect_timer.stop(); self.connect_to_device()
    def manual_disconnect(self): self.reconnect_timer.stop(); self.disconnect_device()
    def manual_reconnect(self): self.log("Manual reconnect..."); self.disconnect_device(); self.reconnect_timer.start(500)

    def connect_to_device(self):
        if self.state != "connected":
            self.update_ui_state("connecting"); self.log(f"Attempting connection to {ARDUINO_PORT}...")
            self.serial_worker = SerialWorker(ARDUINO_PORT, 9600)
            self.serial_worker.connection_status.connect(self.on_connection_status); self.serial_worker.data_received.connect(self.on_data_received); self.serial_worker.start()
    
    def disconnect_device(self):
        if self.serial_worker: self.serial_worker.stop(); self.serial_worker.wait(); self.serial_worker = None
        self.update_ui_state("disconnected")

    def on_connection_status(self, is_connected, message):
        self.log(message)
        if is_connected: self.update_ui_state("connected"); self.set_speed('3') # Default to Fast speed
        else: self.disconnect_device(); self.update_ui_state("reconnecting"); self.reconnect_timer.start(RECONNECT_DELAY)
    
    def on_data_received(self, data):
        if '?' in data and self.serial_worker: self.serial_worker.send(self.latest_command)
        if 'O' in data and not self.is_obstacle_flashing: self.start_obstacle_warning()
        
    def set_speed(self, speed_char):
        if self.serial_worker: self.serial_worker.send(speed_char); self.log(f"Speed set to: {self.speed_buttons[speed_char].text()}")
        self.update_speed_buttons(speed_char)

    def update_speed_buttons(self, selected_speed_char):
        for speed_char, button in self.speed_buttons.items():
            is_selected = (speed_char == selected_speed_char)
            button.setProperty("speed_selected", is_selected)
            button.style().polish(button)

    def start_obstacle_warning(self): self.is_obstacle_flashing = True; self.obstacle_flash_timer.start(300)
    def stop_obstacle_warning(self): self.is_obstacle_flashing = False; self.obstacle_flash_timer.stop(); self.update_ui_state(self.state)

    def toggle_obstacle_warning(self):
        if self.status_label.property("visible_state") == False:
            self.status_label.setText("OBSTACLE"); self.status_label.setStyleSheet("color: #DA373C;"); self.status_label.setProperty("visible_state", True)
        else: self.status_label.setStyleSheet("color: #1E2124;"); self.status_label.setProperty("visible_state", False)

    def update_frame(self):
        if not self.cap or not self.cap.isOpened(): self.camera_label.setText("Camera Not Available"); return
        ret, frame = self.cap.read()
        if not ret: return
        frame = cv2.flip(frame, 1); image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        command, gesture_name, processed_image = self.recognizer.get_stable_gesture(image_rgb)
        
        if not self.is_obstacle_flashing:
             if self.state == "connected": self.status_label.setText(gesture_name)
        else: # Stop flashing if no longer an obstacle
            if not self.recognizer.last_detected_gesture == 'R' or self.recognizer.confirmed_gesture == 'L': self.stop_obstacle_warning()

        self.latest_command = command
        h, w, ch = processed_image.shape; qt_image = QImage(processed_image.data, w, h, ch * w, QImage.Format_RGB888)
        self.camera_label.setPixmap(QPixmap.fromImage(qt_image).scaled(self.camera_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def closeEvent(self, event): self.reconnect_timer.stop(); self.disconnect_device(); event.accept()
    def log(self, message): self.debug_console.append(f"{time.strftime('%H:%M:%S')} > {message}")
    def populate_cameras(self):
        self.camera_combo.clear()
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened(): self.camera_combo.addItem(f"Camera {i}"); cap.release()
    def change_camera(self, index):
        if self.cap: self.cap.release()
        self.cap = cv2.VideoCapture(index)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = GestureControlApp()
    window.show()
    sys.exit(app.exec_())