/* Tiny Arduino API stand-in: lets the .ino files be compiled by the laptop's C++
 * compiler to catch typos and type errors. It does NOT prove they run on an Uno. */
#pragma once
#include <stdint.h>
#include <stddef.h>
#define PROGMEM
#define F(s) (s)
#define HIGH 1
#define LOW 0
#define INPUT 0
#define OUTPUT 1
#define INPUT_PULLUP 2
#define LED_BUILTIN 13
typedef bool boolean;
void pinMode(uint8_t, uint8_t);
void digitalWrite(uint8_t, uint8_t);
int digitalRead(uint8_t);
unsigned long millis(void);
void delayMicroseconds(unsigned int);
struct HardwareSerial {
    void begin(unsigned long);
    void print(const char *);
    void print(int);
    void print(unsigned int);
    void print(long);
    void print(unsigned long);
    void println(const char *);
    void println(unsigned long);
    void println(void);
};
extern HardwareSerial Serial;
