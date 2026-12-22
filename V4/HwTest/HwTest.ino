// Prova dei collegamenti. RUOTE SOLLEVATE. Staccare l'HC-05 dai pin 0/1.
// Monitor seriale a 9600 baud:
//   a / b      lato ENA / lato ENB avanti per 1 s
//   p          rampa PWM sul lato ENA, per trovare il PWM minimo (un tasto ferma)
//   0..7       accende un bit del primo registro luci
//   q w e r t y u i   accende un bit del secondo registro luci
//   s          distanze dei sensori su 22/23 e 24/25
// Con la shield V3 (decommentare SHIELD_V3): 0..7 fari, q..i freni, z x c v n m , . frecce

// #define SHIELD_V3

const uint8_t ENA = 2, IN1 = 3, IN2 = 4, IN3 = 5, IN4 = 6, ENB = 7;
const uint8_t LIGHT_CLOCK = 14, LIGHT_LATCH = 15, LIGHT_DATA = 16;

void side(uint8_t en, uint8_t inA, uint8_t inB, uint8_t pwm) {
  digitalWrite(inA, LOW);
  digitalWrite(inB, pwm ? HIGH : LOW);
  analogWrite(en, pwm);
}

void lights(uint8_t first, uint8_t second, uint8_t third = 0) {
  digitalWrite(LIGHT_LATCH, LOW);
#ifdef SHIELD_V3
  // first = U1 fari, second = U2 freni, third = U3 frecce: si spedisce prima il piu' lontano
  shiftOut(LIGHT_DATA, LIGHT_CLOCK, MSBFIRST, third);
  shiftOut(LIGHT_DATA, LIGHT_CLOCK, MSBFIRST, second);
  shiftOut(LIGHT_DATA, LIGHT_CLOCK, MSBFIRST, first);
#else
  (void)third;
  shiftOut(LIGHT_DATA, LIGHT_CLOCK, MSBFIRST, first);
  shiftOut(LIGHT_DATA, LIGHT_CLOCK, MSBFIRST, second);
#endif
  digitalWrite(LIGHT_LATCH, HIGH);
}

long distanceCm(uint8_t trig, uint8_t echo) {
  digitalWrite(trig, LOW);
  delayMicroseconds(2);
  digitalWrite(trig, HIGH);
  delayMicroseconds(10);
  digitalWrite(trig, LOW);
  return pulseIn(echo, HIGH, 25000) / 58;
}

void setup() {
  for (uint8_t pin = ENA; pin <= ENB; pin++) pinMode(pin, OUTPUT);
  for (uint8_t pin = LIGHT_CLOCK; pin <= LIGHT_DATA; pin++) pinMode(pin, OUTPUT);
  pinMode(22, OUTPUT);
  pinMode(23, INPUT);
  pinMode(24, OUTPUT);
  pinMode(25, INPUT);
  lights(0, 0);
  Serial.begin(9600);
  Serial.println(F("Comandi: a b p 0-7 qwertyui s"));
}

void loop() {
  if (!Serial.available()) return;
  char c = Serial.read();
  const char* second = "qwertyui";
  const char* third = "zxcvnm,.";

  if (c == 'a') {
    Serial.println(F("Lato ENA"));
    side(ENA, IN1, IN2, 150);
    delay(1000);
    side(ENA, IN1, IN2, 0);
  } else if (c == 'b') {
    Serial.println(F("Lato ENB"));
    side(ENB, IN3, IN4, 150);
    delay(1000);
    side(ENB, IN3, IN4, 0);
  } else if (c == 'p') {
    delay(100);
    while (Serial.available()) Serial.read();  // scarta il fine riga
    for (int pwm = 40; pwm <= 150 && !Serial.available(); pwm += 10) {
      Serial.println(pwm);
      side(ENA, IN1, IN2, pwm);
      delay(500);
    }
    side(ENA, IN1, IN2, 0);
  } else if (c >= '0' && c <= '7') {
    lights(1 << (c - '0'), 0);
  } else if (c && strchr(second, c)) {
    lights(0, 1 << (strchr(second, c) - second));
  } else if (c && strchr(third, c)) {
    lights(0, 0, 1 << (strchr(third, c) - third));
  } else if (c == 's') {
    Serial.print(F("22/23: "));
    Serial.print(distanceCm(22, 23));
    delay(60);
    Serial.print(F(" cm   24/25: "));
    Serial.print(distanceCm(24, 25));
    Serial.println(F(" cm"));
  }
}
