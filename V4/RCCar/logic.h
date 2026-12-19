// Logica senza pin: lettura comandi, mescolamento sterzo, ostacoli.
// Autotest: compilare con -DSELFTEST.
#pragma once
#include <Arduino.h>

struct Command {
  int gas;    // -100..100
  int steer;  // -100..100, positivo = destra
  int limit;  // 0..100
  int flags;  // vedi FLAG_*
};

const int FLAG_HEADLIGHTS = 1, FLAG_LEFT = 2, FLAG_RIGHT = 4, FLAG_HORN = 8, FLAG_OBSTACLE = 16;

// "C,<gas>,<sterzo>,<limite>,<flag>". Se la riga non e' valida, out resta invariato.
bool parseCommand(const char* line, Command& out) {
  int gas, steer, limit, flags;
  char extra;
  if (sscanf(line, "C,%d,%d,%d,%d%c", &gas, &steer, &limit, &flags, &extra) != 4) return false;
  if (abs(gas) > 100 || abs(steer) > 100 || limit < 0 || limit > 100 || flags < 0 || flags > 31) return false;
  out = {gas, steer, limit, flags};
  return true;
}

void mixDrive(int gas, int steer, int limit, int& left, int& right) {
  long l = gas + steer;
  long r = gas - steer;
  long peak = max(abs(l), abs(r));
  if (peak > 100) {
    l = l * 100 / peak;
    r = r * 100 / peak;
  }
  left = l * limit / 100;
  right = r * limit / 100;
}

uint8_t toPwm(int percent, uint8_t minPwm, uint8_t maxPwm) {
  if (percent == 0) return 0;
  return minPwm + (long)(maxPwm - minPwm) * abs(percent) / 100;
}

// I sensori sono frontali: blocca solo l'avanti. 0 cm = nessun eco.
bool isBlocked(int gas, int leftCm, int rightCm, int stopCm) {
  bool near = (leftCm > 0 && leftCm < stopCm) || (rightCm > 0 && rightCm < stopCm);
  return gas > 0 && near;
}

class LineBuffer {
 public:
  // Ritorna la riga quando arriva '\n', altrimenti nullptr. Le righe troppo lunghe si scartano.
  const char* push(char c) {
    if (c == '\r') return nullptr;
    if (c != '\n') {
      if (len < sizeof(buf) - 1) buf[len++] = c;
      else overflow = true;
      return nullptr;
    }
    buf[len] = '\0';
    bool ok = !overflow;
    len = 0;
    overflow = false;
    return ok ? buf : nullptr;
  }

 private:
  char buf[32];
  uint8_t len = 0;
  bool overflow = false;
};

#ifdef SELFTEST
#define CHECK(x)                    \
  if (!(x)) {                       \
    Serial.print(F("FAIL riga "));  \
    Serial.println(__LINE__);       \
    failures++;                     \
  }

void selfTest() {
  int failures = 0;
  Command c = {0, 0, 0, 0};
  CHECK(parseCommand("C,50,-20,80,17", c) && c.gas == 50 && c.steer == -20 && c.limit == 80 && c.flags == 17);
  CHECK(!parseCommand("C,50,-2", c));
  CHECK(!parseCommand("C,101,0,80,0", c));
  CHECK(!parseCommand("C,0,0,80,0xyz", c));
  CHECK(c.gas == 50);
  int l, r;
  mixDrive(100, 0, 100, l, r);   CHECK(l == 100 && r == 100);
  mixDrive(0, 100, 100, l, r);   CHECK(l == 100 && r == -100);
  mixDrive(50, 100, 100, l, r);  CHECK(l == 100 && r == -33);
  mixDrive(100, 0, 50, l, r);    CHECK(l == 50 && r == 50);
  CHECK(toPwm(0, 80, 150) == 0 && toPwm(50, 80, 150) == 115 && toPwm(-100, 80, 150) == 150);
  CHECK(isBlocked(50, 10, 0, 20));
  CHECK(isBlocked(50, 0, 10, 20));
  CHECK(!isBlocked(-50, 10, 10, 20));
  CHECK(!isBlocked(0, 10, 10, 20));
  CHECK(!isBlocked(50, 0, 0, 20));
  LineBuffer b;
  for (int i = 0; i < 50; i++) CHECK(b.push('x') == nullptr);
  CHECK(b.push('\n') == nullptr);
  b.push('o');
  b.push('k');
  const char* s = b.push('\n');
  CHECK(s && strcmp(s, "ok") == 0);
  Serial.println(failures ? F("SELFTEST FALLITO") : F("SELFTEST OK"));
}
#endif
