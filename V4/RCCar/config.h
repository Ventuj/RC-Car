// Pin e tarature. Correggere i valori "da verificare" dopo la prova con HwTest.
#pragma once
#include <Arduino.h>

// L298N: ENA/IN1/IN2 = lato destro, ENB/IN3/IN4 = lato sinistro (da verificare)
const uint8_t ENA = 2, IN1 = 3, IN2 = 4, IN3 = 5, IN4 = 6, ENB = 7;
const bool RIGHT_INVERT = false;  // true se il lato destro gira al contrario
const bool LEFT_INVERT = false;
const uint8_t MIN_PWM = 90;       // sotto questo valore i motori non partono (da tarare)

const uint8_t LED_GREEN = 8, LED_RED = 9, BUZZER = 10;
const uint8_t LIGHT_CLOCK = 14, LIGHT_LATCH = 15, LIGHT_DATA = 16;  // 74HC595 luci
const uint8_t BAR_DATA = 17, BAR_LATCH = 18, BAR_CLOCK = 19;        // 74HC595 barra
const uint8_t IND_LEFT = 0xC0, IND_RIGHT = 0x03;                    // bit frecce (da verificare)

// Sensori, entrambi frontali (quale sia il sinistro e' da verificare)
const uint8_t TRIG_LEFT = 22, ECHO_LEFT = 23, TRIG_RIGHT = 24, ECHO_RIGHT = 25;
const int STOP_CM = 20;
