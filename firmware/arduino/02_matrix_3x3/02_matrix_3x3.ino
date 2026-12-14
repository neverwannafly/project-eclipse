/*
 * Project Eclipse - Stage 1, sketch 02: 3x3 KEY MATRIX (with diodes)
 * ------------------------------------------------------------------
 * Goal: read 9 buttons with only 6 pins - exactly how the Corne reads 21 keys
 * per half with 10 pins.
 *
 * Wiring (see README.md):
 *   ROWS    R1 = D2, R2 = D3, R3 = D4      (we drive ONE row LOW at a time)
 *   COLUMNS C1 = D5, C2 = D6, C3 = D7      (inputs with pull-up)
 *   Each key: column wire -> button -> diode -> row wire
 *             diode's black stripe (cathode) faces the ROW.
 *
 * How scanning works:
 *   1. Make row R1 an OUTPUT at LOW (0 V). Leave R2 and R3 "floating"
 *      (INPUT, not connected to anything inside the chip).
 *   2. Read C1, C2, C3. They are pulled up to HIGH. A column reads LOW only if
 *      a key in row R1 is pressed (current flows column -> key -> diode -> R1).
 *   3. Release R1 (back to INPUT), do the same for R2, then R3. Repeat forever.
 *   A full scan takes well under 1 ms, so it feels instant.
 *
 * Why unused rows are INPUT and not HIGH: if they were HIGH, pressing two keys
 * in one column (without diodes) would connect a HIGH pin straight to a LOW pin -
 * a short circuit that can damage the Uno. INPUT is always safe.
 *
 * Debounce: each key keeps its own timer; a change only counts once the key has
 * been steady for DEBOUNCE_MS (8 ms).
 */

const uint8_t ROWS = 3;
const uint8_t COLS = 3;
const uint8_t rowPins[ROWS] = {2, 3, 4};  // R1, R2, R3
const uint8_t colPins[COLS] = {5, 6, 7};  // C1, C2, C3
const unsigned long DEBOUNCE_MS = 8;

bool stable[ROWS][COLS];               // debounced state: true = down
bool lastRaw[ROWS][COLS];              // last raw reading
unsigned long changedAt[ROWS][COLS];   // when the raw reading last changed

void setup() {
  for (uint8_t r = 0; r < ROWS; r++) {
    pinMode(rowPins[r], INPUT);          // all rows "floating" to start
  }
  for (uint8_t c = 0; c < COLS; c++) {
    pinMode(colPins[c], INPUT_PULLUP);   // columns read HIGH unless a key pulls them LOW
  }
  for (uint8_t r = 0; r < ROWS; r++) {
    for (uint8_t c = 0; c < COLS; c++) {
      stable[r][c] = false;
      lastRaw[r][c] = false;
      changedAt[r][c] = 0;
    }
  }
  Serial.begin(115200);
  Serial.println(F("02_matrix_3x3 ready. Press any of the 9 keys."));
}

void loop() {
  for (uint8_t r = 0; r < ROWS; r++) {
    // select this row: drive it LOW
    pinMode(rowPins[r], OUTPUT);
    digitalWrite(rowPins[r], LOW);
    delayMicroseconds(10);  // let the wires settle

    for (uint8_t c = 0; c < COLS; c++) {
      bool raw = (digitalRead(colPins[c]) == LOW);  // LOW = key down
      unsigned long now = millis();

      if (raw != lastRaw[r][c]) {        // raw reading changed: restart timer
        lastRaw[r][c] = raw;
        changedAt[r][c] = now;
      }
      if (raw != stable[r][c] && (now - changedAt[r][c]) >= DEBOUNCE_MS) {
        stable[r][c] = raw;              // steady long enough: accept it
        Serial.print(F("R"));
        Serial.print(r + 1);
        Serial.print(F(" C"));
        Serial.print(c + 1);
        Serial.println(raw ? F(" down") : F(" up"));
      }
    }

    // un-select the row: back to floating
    pinMode(rowPins[r], INPUT);
  }
}
