// Pin e tarature. Correggere i valori "da verificare" dopo la prova con HwTest.
#pragma once
#include <Arduino.h>

// Togliere il commento solo con la shield V3 (V5/pcb): tre registri fari, freni, frecce.
// #define SHIELD_V3

// L298N: ENA/IN1/IN2 = lato destro, ENB/IN3/IN4 = lato sinistro (da verificare)
const uint8_t ENA = 2, IN1 = 3, IN2 = 4, IN3 = 5, IN4 = 6, ENB = 7;
const bool RIGHT_INVERT = false;  // true se il lato destro gira al contrario
const bool LEFT_INVERT = false;
const uint8_t MIN_PWM = 90;       // sotto questo valore i motori non partono (da tarare)
const uint8_t MAX_PWM = 180;      // circa 7 V medi: oltre i 6 V nominali, controllare che i motori non scaldino

const uint8_t LED_GREEN = 8, LED_RED = 9, BUZZER = 10;
const uint8_t LIGHT_CLOCK = 14, LIGHT_LATCH = 15, LIGHT_DATA = 16;  // 74HC595 luci
const uint8_t BAR_DATA = 17, BAR_LATCH = 18, BAR_CLOCK = 19;        // 74HC595 barra
const uint8_t IND_LEFT_FRONT = 0xC0, IND_RIGHT_FRONT = 0x03;  // 2 LED esterni, verificati
const uint8_t IND_LEFT_REAR = 0x30, IND_RIGHT_REAR = 0x0C;    // dietro il cablaggio va dal centro

// Sensori, entrambi frontali: 22/23 = destro, 24/25 = sinistro (verificato)
const uint8_t TRIG_LEFT = 24, ECHO_LEFT = 25, TRIG_RIGHT = 22, ECHO_RIGHT = 23;
const int STOP_CM = 20;

// Shield V3: stessi bit per fari, freni e frecce. Sinistra Q0-Q3, destra Q4-Q7.
const uint8_t V3_LEFT = 0x0F, V3_RIGHT = 0xF0;
