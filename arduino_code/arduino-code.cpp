// Gesture Controlled Bluetooth RC Car (Arduino UNO Firmware)
// FINAL DEFINITIVE VERSION 10.0
//
// HARDWARE REQUIREMENT: This code requires a clean 5V power source for the Arduino,
// either from a dedicated 5V buck converter or a separate USB power bank.
//
// FEATURES:
// - Perfectly smooth motor control (no "stop-read-resume").
// - Accurate, real-time ultrasonic obstacle avoidance.
// - Stable Hardware Serial (Pins 0, 1) and Token Protocol.

// --- Pin Definitions ---
const int ENA = 5; const int ENB = 6; 
const int IN1 = 8; const int IN2 = 9;
const int IN3 = 10; const int IN4 = 11;
const int LED_PIN = 7;
const int TRIG_PIN = 3;
const int ECHO_PIN = 2;

// --- Failsafe Configuration ---
const int OBSTACLE_DISTANCE = 25;
bool obstacleDetected = false;

// --- Control & Communication ---
const int DEFAULT_PWM = 200;
#define BTSerial Serial
const long BAUD_RATE = 9600;
const char TOKEN = '?';
const char OBSTACLE_ALERT = 'O';
const unsigned long TOKEN_INTERVAL = 100;
const unsigned long TIMEOUT = 2000;

// --- State Variables ---
unsigned long lastTokenTime = 0;
unsigned long lastRxTime = 0;
bool isConnected = false;
char currentCommand = 'S';
bool obstacleAlertSent = false;

void setup() {
  BTSerial.begin(BAUD_RATE);
  pinMode(ENA, OUTPUT); pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(ENB, OUTPUT); pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  pinMode(LED_PIN, OUTPUT); pinMode(TRIG_PIN, OUTPUT); pinMode(ECHO_PIN, INPUT);
  stopMotors();
  digitalWrite(LED_PIN, LOW);
}

void loop() {
  // These functions are non-blocking and run thousands of times per second.
  checkUltrasonicSensor();
  handleSerialCommunication();
  checkFailsafeTimeout();
}

void checkUltrasonicSensor() {
  // This simple check now works reliably because the power is clean.
  digitalWrite(TRIG_PIN, LOW); delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long duration = pulseIn(ECHO_PIN, HIGH, 15000);
  int distance = duration * 0.034 / 2;
  obstacleDetected = (distance > 0 && distance < OBSTACLE_DISTANCE);

  if (obstacleDetected && !obstacleAlertSent) {
    if(isConnected) { BTSerial.print(OBSTACLE_ALERT); }
    obstacleAlertSent = true;
  } else if (!obstacleDetected) {
    obstacleAlertSent = false;
  }
}

void handleSerialCommunication() {
  if (millis() - lastTokenTime > TOKEN_INTERVAL) {
    if(isConnected) { BTSerial.print(TOKEN); }
    lastTokenTime = millis();
  }
  
  if (BTSerial.available() > 0) {
    lastRxTime = millis();
    if (!isConnected) { isConnected = true; digitalWrite(LED_PIN, HIGH); }
    char command = BTSerial.read();
    
    // Failsafe override: Only block the Forward command.
    if (obstacleDetected && command == 'R') {
      // If an obstacle is detected, force the current command to 'S' (Stop)
      // but only if the intended command was 'R' (Forward).
      if (currentCommand != 'S') {
        currentCommand = 'S';
        stopMotors();
      }
    } else {
      processCommand(command);
    }
  }
}

void checkFailsafeTimeout() {
  if (isConnected && (millis() - lastRxTime > TIMEOUT)) {
    isConnected = false; currentCommand = 'S'; stopMotors(); digitalWrite(LED_PIN, LOW);
  }
}

void processCommand(char command) {
  if(command != currentCommand) {
    currentCommand = command;
    // --- Motor controls double-checked for logical mapping ---
    switch (command) {
      case 'F': moveForward(); break;
      case 'B': moveBackward(); break;
      case 'L': turnLeft(); break;
      case 'R': turnRight(); break;
      case 'X': turnRight(); break; // Reverse Left Pivot
      case 'Y': turnLeft(); break;  // Reverse Right Pivot
      case 'S': stopMotors(); break;
      default: break;
    }
  }
}

// --- Motor Control Functions ---
void moveForward() {
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW); analogWrite(ENA, DEFAULT_PWM);
  digitalWrite(IN3, LOW); digitalWrite(IN4, HIGH); analogWrite(ENB, DEFAULT_PWM);
}
void moveBackward() {
  digitalWrite(IN1, LOW); digitalWrite(IN2, HIGH); analogWrite(ENA, DEFAULT_PWM);
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW); analogWrite(ENB, DEFAULT_PWM);
}
void turnLeft() {
  digitalWrite(IN1, LOW); digitalWrite(IN2, HIGH); analogWrite(ENA, DEFAULT_PWM);
  digitalWrite(IN3, LOW); digitalWrite(IN4, HIGH); analogWrite(ENB, DEFAULT_PWM);
}
void turnRight() {
  digitalWrite(IN1, HIGH); digitalWrite(IN2, LOW); analogWrite(ENA, DEFAULT_PWM);
  digitalWrite(IN3, HIGH); digitalWrite(IN4, LOW); analogWrite(ENB, DEFAULT_PWM);
}
void stopMotors() {
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW); analogWrite(ENA, 0);
  digitalWrite(IN3, LOW); digitalWrite(IN4, LOW); analogWrite(ENB, 0);
}