// RC Car V4: guida via Bluetooth (HC-05 su Serial, pin 0/1, 9600 baud).
// Staccare l'HC-05 prima di caricare lo sketch.
#include "config.h"
#include "logic.h"

const unsigned long LINK_TIMEOUT_MS = 500;
const unsigned long SENSOR_EVERY_MS = 60;
const unsigned long STATUS_EVERY_MS = 200;
const unsigned long ECHO_TIMEOUT_US = 6000;  // circa 1 m
const unsigned long BRAKE_LIGHT_MS = 300;
const unsigned long BLINK_MS = 400;

Command cmd = {0, 0, 0, FLAG_OBSTACLE};
LineBuffer lines;
unsigned long lastCommand = 0, lastSensor = 0, lastStatus = 0, brakeStart = 0;
bool received = false, braking = false, hornOn = false;
int leftCm = 0, rightCm = 0;

void setMotor(uint8_t en, uint8_t inA, uint8_t inB, int percent, bool invert) {
  bool forward = (percent > 0) != invert;
  digitalWrite(inA, percent != 0 && !forward);
  digitalWrite(inB, percent != 0 && forward);
  analogWrite(en, toPwm(percent, MIN_PWM, MAX_PWM));
}

void shiftByte(uint8_t data, uint8_t clock, uint8_t value) {
  shiftOut(data, clock, MSBFIRST, value);
}

void readCommands() {
  while (Serial.available()) {
    const char* line = lines.push(Serial.read());
    int previousGas = abs(cmd.gas);
    if (line && parseCommand(line, cmd)) {
      lastCommand = millis();
      received = true;
      if (previousGas - abs(cmd.gas) >= 10) {
        braking = true;
        brakeStart = millis();
      }
    }
  }
}

int readDistance(uint8_t trig, uint8_t echo) {
  digitalWrite(trig, LOW);
  delayMicroseconds(2);
  digitalWrite(trig, HIGH);
  delayMicroseconds(10);
  digitalWrite(trig, LOW);
  return pulseIn(echo, HIGH, ECHO_TIMEOUT_US) / 58;
}

void readSensors() {
  static bool leftTurn = true;
  if (millis() - lastSensor < SENSOR_EVERY_MS) return;
  lastSensor = millis();
  if (leftTurn) leftCm = readDistance(TRIG_LEFT, ECHO_LEFT);
  else rightCm = readDistance(TRIG_RIGHT, ECHO_RIGHT);
  leftTurn = !leftTurn;
}

void updateLights(int flags, bool blocked) {
  if (braking && millis() - brakeStart >= BRAKE_LIGHT_MS) braking = false;
  uint8_t front = (flags & FLAG_HEADLIGHTS) ? 0xFF : 0;
  uint8_t rear = (braking || blocked) ? 0xFF : 0;
  bool blinkOn = (millis() / BLINK_MS) % 2 == 0;

#ifdef SHIELD_V3
  uint8_t arrows = 0;  // davanti e dietro condividono l'uscita
  if (flags & FLAG_LEFT) arrows |= V3_LEFT;
  if (flags & FLAG_RIGHT) arrows |= V3_RIGHT;

  digitalWrite(LIGHT_LATCH, LOW);
  shiftByte(LIGHT_DATA, LIGHT_CLOCK, blinkOn ? arrows : 0);  // U3, il piu' lontano
  shiftByte(LIGHT_DATA, LIGHT_CLOCK, rear);                  // U2 freni
  shiftByte(LIGHT_DATA, LIGHT_CLOCK, front);                 // U1 fari
  digitalWrite(LIGHT_LATCH, HIGH);
#else
  uint8_t indFront = 0, indRear = 0;
  if (flags & FLAG_LEFT) { indFront |= IND_LEFT_FRONT; indRear |= IND_LEFT_REAR; }
  if (flags & FLAG_RIGHT) { indFront |= IND_RIGHT_FRONT; indRear |= IND_RIGHT_REAR; }
  front = blinkOn ? front | indFront : front & ~indFront;
  rear = blinkOn ? rear | indRear : rear & ~indRear;

  digitalWrite(LIGHT_LATCH, LOW);
  shiftByte(LIGHT_DATA, LIGHT_CLOCK, front);
  shiftByte(LIGHT_DATA, LIGHT_CLOCK, rear);
  digitalWrite(LIGHT_LATCH, HIGH);
#endif
}

void updateBar(int limit) {
  int n = (limit * 8 + 50) / 100;
  digitalWrite(BAR_LATCH, LOW);
  shiftByte(BAR_DATA, BAR_CLOCK, n ? (0xFF << (8 - n)) & 0xFF : 0);
  digitalWrite(BAR_LATCH, HIGH);
}

void updateHorn(bool on) {
  if (on == hornOn) return;  // richiamare tone() a ogni giro disturba il suono
  hornOn = on;
  if (on) tone(BUZZER, 400);
  else noTone(BUZZER);
}

void setup() {
  const uint8_t outputs[] = {ENA, IN1, IN2, IN3, IN4, ENB, LED_GREEN, LED_RED, BUZZER,
                             LIGHT_CLOCK, LIGHT_LATCH, LIGHT_DATA, BAR_DATA, BAR_LATCH, BAR_CLOCK,
                             TRIG_LEFT, TRIG_RIGHT};
  for (uint8_t pin : outputs) pinMode(pin, OUTPUT);
  pinMode(ECHO_LEFT, INPUT);
  pinMode(ECHO_RIGHT, INPUT);
  Serial.begin(9600);
#ifdef SELFTEST
  selfTest();
#endif
}

void loop() {
  readCommands();
  readSensors();

  bool linkAlive = received && millis() - lastCommand < LINK_TIMEOUT_MS;
  // Senza collegamento restano solo i fari com'erano: niente motori, frecce, clacson.
  int flags = linkAlive ? cmd.flags : cmd.flags & FLAG_HEADLIGHTS;
  int gas = linkAlive ? cmd.gas : 0;
  int steer = linkAlive ? cmd.steer : 0;

  bool blocked = (flags & FLAG_OBSTACLE) && isBlocked(gas, leftCm, rightCm, STOP_CM);
  int left, right;
  mixDrive(blocked ? 0 : gas, steer, linkAlive ? cmd.limit : 0, left, right);
  setMotor(ENA, IN1, IN2, right, RIGHT_INVERT);
  setMotor(ENB, IN3, IN4, left, LEFT_INVERT);

  updateLights(flags, blocked);
  updateBar(linkAlive ? cmd.limit : 0);
  updateHorn(flags & FLAG_HORN);
  digitalWrite(LED_GREEN, linkAlive);
  digitalWrite(LED_RED, !linkAlive);

  if (millis() - lastStatus >= STATUS_EVERY_MS) {
    lastStatus = millis();
    Serial.print(F("S,"));
    Serial.print(leftCm);
    Serial.print(',');
    Serial.print(rightCm);
    Serial.print(',');
    Serial.println(blocked ? 1 : 0);
  }
}
