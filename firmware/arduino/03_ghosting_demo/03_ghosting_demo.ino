/*
 * Project Eclipse - Stage 1, sketch 03: GHOSTING DEMO
 * ---------------------------------------------------
 * Same wiring as 02_matrix_3x3. This sketch prints the whole 3x3 grid every
 * time something changes, so you can SEE a "ghost" key appear.
 *
 * The experiment:
 *   A. With diodes: hold R1C1 + R1C2 + R2C1. The grid shows 3 keys. Correct.
 *   B. Replace the diodes of those 4 keys (R1C1, R1C2, R2C1, R2C2) with plain
 *      jumper wires. Hold the same 3 keys. The grid shows 4 keys - R2C2 lights up
 *      even though you are not touching it. That 4th key is the GHOST.
 *
 * Why the ghost appears (no diodes):
 *   While row R2 is driven LOW, current can sneak backwards:
 *     C2 -> R1C2 (held) -> row R1 wire -> R1C1 (held) -> C1 -> R2C1 (held) -> R2 (LOW)
 *   So column C2 reads LOW during the R2 scan, which looks exactly like R2C2.
 *   A diode only lets current flow one way (column -> row), which blocks the
 *   backwards step "row R1 wire -> R1C1 -> C1". No sneak path, no ghost.
 *
 * The sketch also warns whenever 4 keys form a rectangle: with diodes that can
 * be 4 real presses; without diodes one of them may be a ghost.
 */

const uint8_t ROWS = 3;
const uint8_t COLS = 3;
const uint8_t rowPins[ROWS] = {2, 3, 4};  // R1, R2, R3
const uint8_t colPins[COLS] = {5, 6, 7};  // C1, C2, C3
const unsigned long DEBOUNCE_MS = 8;

bool stable[ROWS][COLS];
bool lastRaw[ROWS][COLS];
unsigned long changedAt[ROWS][COLS];

void printGrid() {
  Serial.println(F("     C1 C2 C3"));
  for (uint8_t r = 0; r < ROWS; r++) {
    Serial.print(F("R"));
    Serial.print(r + 1);
    Serial.print(F("   "));
    for (uint8_t c = 0; c < COLS; c++) {
      Serial.print(stable[r][c] ? F(" # ") : F(" . "));
    }
    Serial.println();
  }
  // look for any rectangle of 4 down keys
  for (uint8_t r1 = 0; r1 < ROWS; r1++) {
    for (uint8_t r2 = r1 + 1; r2 < ROWS; r2++) {
      for (uint8_t c1 = 0; c1 < COLS; c1++) {
        for (uint8_t c2 = c1 + 1; c2 < COLS; c2++) {
          if (stable[r1][c1] && stable[r1][c2] && stable[r2][c1] && stable[r2][c2]) {
            Serial.print(F("!! rectangle R"));
            Serial.print(r1 + 1);
            Serial.print(F("/R"));
            Serial.print(r2 + 1);
            Serial.print(F(" x C"));
            Serial.print(c1 + 1);
            Serial.print(F("/C"));
            Serial.print(c2 + 1);
            Serial.println(F(" - if you hold only 3 of these, the 4th is a GHOST"));
          }
        }
      }
    }
  }
  Serial.println();
}

void setup() {
  for (uint8_t r = 0; r < ROWS; r++) {
    pinMode(rowPins[r], INPUT);
  }
  for (uint8_t c = 0; c < COLS; c++) {
    pinMode(colPins[c], INPUT_PULLUP);
  }
  for (uint8_t r = 0; r < ROWS; r++) {
    for (uint8_t c = 0; c < COLS; c++) {
      stable[r][c] = false;
      lastRaw[r][c] = false;
      changedAt[r][c] = 0;
    }
  }
  Serial.begin(115200);
  Serial.println(F("03_ghosting_demo ready. Hold R1C1 + R1C2 + R2C1 and watch R2C2."));
  printGrid();
}

void loop() {
  bool changed = false;
  for (uint8_t r = 0; r < ROWS; r++) {
    pinMode(rowPins[r], OUTPUT);   // select row: LOW
    digitalWrite(rowPins[r], LOW);
    delayMicroseconds(10);
    for (uint8_t c = 0; c < COLS; c++) {
      bool raw = (digitalRead(colPins[c]) == LOW);
      unsigned long now = millis();
      if (raw != lastRaw[r][c]) {
        lastRaw[r][c] = raw;
        changedAt[r][c] = now;
      }
      if (raw != stable[r][c] && (now - changedAt[r][c]) >= DEBOUNCE_MS) {
        stable[r][c] = raw;
        changed = true;
      }
    }
    pinMode(rowPins[r], INPUT);    // un-select row: floating (never HIGH - see sketch 02)
  }
  if (changed) {
    printGrid();
  }
}
