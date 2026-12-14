/*
 * Project Eclipse - Stage 1, sketch 01: ONE KEY
 * ------------------------------------------------
 * Goal: read one push button the same way a keyboard reads a key switch,
 * and print "pressed" / "released" exactly once per press.
 *
 * Wiring (see README.md):
 *   button leg A  -> Uno pin D2
 *   button leg B  -> Uno GND
 * That's it. No resistor needed: we turn on the Uno's built-in "pull-up".
 *
 * New words:
 *   INPUT_PULLUP - the pin is an input with a weak internal resistor to 5 V.
 *                  Button NOT pressed -> pin reads HIGH (1).
 *                  Button pressed     -> pin is connected to GND -> reads LOW (0).
 *                  So "LOW means pressed". Keyboards work the same way.
 *   Bounce       - a real switch's metal contacts rattle for a few milliseconds
 *                  when they close or open, so the pin flickers LOW/HIGH/LOW.
 *   Debounce     - ignore changes until the pin has been steady for DEBOUNCE_MS.
 *                  ZMK does the same thing (5 ms by default).
 */

const uint8_t KEY_PIN = 2;               // the button is on D2
const unsigned long DEBOUNCE_MS = 10;    // how long the pin must stay steady

bool stableState = HIGH;        // the debounced (trusted) state. HIGH = not pressed
bool lastReading = HIGH;        // what the pin said last time we looked
unsigned long lastChangeMs = 0; // when the raw reading last changed
unsigned long pressCount = 0;

void setup() {
  pinMode(KEY_PIN, INPUT_PULLUP);  // input + internal pull-up resistor
  pinMode(LED_BUILTIN, OUTPUT);    // the small "L" LED on the Uno (pin 13)
  Serial.begin(115200);            // Serial Monitor must be set to 115200 baud
  Serial.println(F("01_one_key ready. Press the button on D2."));
}

void loop() {
  bool reading = digitalRead(KEY_PIN);

  // The raw pin changed (could be real, could be bounce): restart the timer.
  if (reading != lastReading) {
    lastChangeMs = millis();
    lastReading = reading;
  }

  // The pin has been steady long enough AND differs from what we trusted before:
  // this is a real press or release.
  if ((millis() - lastChangeMs) >= DEBOUNCE_MS && reading != stableState) {
    stableState = reading;
    if (stableState == LOW) {          // LOW = connected to GND = pressed
      pressCount++;
      digitalWrite(LED_BUILTIN, HIGH);
      Serial.print(F("pressed   (#"));
      Serial.print(pressCount);
      Serial.println(F(")"));
    } else {
      digitalWrite(LED_BUILTIN, LOW);
      Serial.println(F("released"));
    }
  }
}
