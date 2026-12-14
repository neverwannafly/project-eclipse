#pragma once
#include <Arduino.h>
#include <Wire.h>
#define SSD1306_SWITCHCAPVCC 0x02
#define SSD1306_WHITE 1
#define SSD1306_BLACK 0
/* signatures copied from Adafruit_SSD1306 / Adafruit_GFX */
class Adafruit_SSD1306 {
  public:
    Adafruit_SSD1306(uint8_t w, uint8_t h, TwoWire *twi, int8_t rst_pin);
    bool begin(uint8_t switchvcc, uint8_t i2caddr);
    void setRotation(uint8_t r);
    void clearDisplay(void);
    void display(void);
    void drawBitmap(int16_t x, int16_t y, const uint8_t bitmap[], int16_t w, int16_t h, uint16_t color);
    void fillRect(int16_t x, int16_t y, int16_t w, int16_t h, uint16_t color);
    void drawRect(int16_t x, int16_t y, int16_t w, int16_t h, uint16_t color);
    void drawFastVLine(int16_t x, int16_t y, int16_t h, uint16_t color);
    void setTextSize(uint8_t s);
    void setTextColor(uint16_t c);
    void setCursor(int16_t x, int16_t y);
    void print(const char *);
};
