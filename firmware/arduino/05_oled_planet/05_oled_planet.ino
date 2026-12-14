/*
 * Project Eclipse - Stage 1, sketch 05_oled_planet: OLED PLANET (right half art)
 * ----------------------------------------------------------------------------
 * Plays the SAME planet animation that the keyboard's left/right OLED plays
 * under ZMK. The frames in planet_frames.h are generated from the PNGs in
 * firmware/animations/frames by png2c.py - do not edit them by hand.
 *
 * Needs two libraries (Arduino IDE -> Tools -> Manage Libraries...):
 *   "Adafruit SSD1306"   (it will offer to install "Adafruit GFX Library" too: say Install All)
 *
 * Wiring (Uno R3 -> 0.91" 128x32 I2C OLED, 4 pins; CHECK the order printed on YOUR module):
 *   OLED GND -> Uno GND
 *   OLED VCC -> Uno 5V   (most modules have a 3.3 V regulator and accept 5 V -
 *                         if yours says "3.3V only", use the Uno's 3.3V pin)
 *   OLED SCL -> Uno A5   (I2C clock)
 *   OLED SDA -> Uno A4   (I2C data)
 *
 * New words:
 *   I2C      - a 2-wire bus (SDA = data, SCL = clock). Every device has an
 *              address; these OLEDs are almost always 0x3C.
 *   PROGMEM  - store the big frame arrays in flash (32 KB) instead of RAM (2 KB).
 *   Rotation - the panel is 128 wide x 32 tall. setRotation(3) turns it into a
 *              32 x 128 "portrait" screen, which is how it sits on the Corne.
 */

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#include "planet_frames.h"

const uint8_t OLED_ADDR = 0x3C;      // try 0x3D if the screen stays dark
const unsigned long FRAME_MS = 125;  // 8 frames per second, same as the keyboard

Adafruit_SSD1306 display(128, 32, &Wire, -1);  // -1 = module has no reset pin

uint8_t frame = 0;
unsigned long lastFrameMs = 0;
unsigned long loops = 0;

// The keyboard draws battery % at the top and a word at the bottom. The Uno has no
// battery, so we draw the same empty battery icon with "--", like ZMK does when it
// does not know the battery level yet.
void drawHud() {
  display.fillRect(0, 0, 32, 10, SSD1306_BLACK);     // top band
  display.fillRect(0, 118, 32, 10, SSD1306_BLACK);   // bottom band
  display.drawRect(0, 2, 9, 7, SSD1306_WHITE);       // battery outline
  display.drawFastVLine(9, 4, 3, SSD1306_WHITE);     // battery nub
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(21, 2);                          // "--" right-aligned
  display.print(F("--"));
  display.setCursor(7, 120);                         // centred word
  display.print(F("UNO"));
}

void setup() {
  Serial.begin(115200);
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("SSD1306 not found at 0x3C - check the 4 wires (SDA=A4, SCL=A5)."));
    for (;;) {
      // stop here
    }
  }
  Serial.println(F("05_oled_planet: OLED found at 0x3C, playing planet."));
  display.setRotation(3);  // portrait. Upside down? change 3 to 1.
  display.clearDisplay();
  display.display();
}

void loop() {
  if (millis() - lastFrameMs < FRAME_MS) {
    return;  // not time for the next frame yet
  }
  lastFrameMs = millis();

  display.clearDisplay();
  // drawBitmap reads the frame straight from flash (PROGMEM)
  display.drawBitmap(0, 0, planet_frames[frame], PLANET_W, PLANET_H, SSD1306_WHITE);
  drawHud();
  display.display();  // send the 512-byte picture to the OLED over I2C

  frame++;
  if (frame >= PLANET_FRAME_COUNT) {
    frame = 0;
    loops++;
    Serial.print(F("loop "));
    Serial.print(loops);
    Serial.print(F(" done ("));
    Serial.print(PLANET_FRAME_COUNT);
    Serial.println(F(" frames)"));
  }
}
