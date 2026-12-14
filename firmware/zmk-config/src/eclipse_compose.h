/*
 * Project Eclipse - frame compositor (pure C, no LVGL / Zephyr dependencies).
 *
 * Takes one portrait 32x128 art frame, paints the little HUD (battery + one word)
 * into its top/bottom bands, and rotates the result into the 128x32 landscape
 * buffer that the SSD1306 actually has.
 *
 * Kept free of LVGL so it can be unit-tested on a laptop (see scripts/test_compose.sh).
 * The Python preview (animations/src/hud.py) implements the same layout.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#define ECLIPSE_PORTRAIT_W 32
#define ECLIPSE_PORTRAIT_H 128
#define ECLIPSE_LANDSCAPE_W 128
#define ECLIPSE_LANDSCAPE_H 32
/* bytes in one 1-bit frame (both orientations): 32 * 128 / 8 */
#define ECLIPSE_FRAME_BYTES 512

struct eclipse_hud {
    bool enabled;       /* false = show the bare art, no HUD */
    int battery;        /* 0..100, or -1 if unknown */
    const char *bottom; /* up to 5 characters, e.g. "BASE"; NULL = nothing */
};

/*
 * src : portrait frame, 32 px wide, rows of 4 bytes, MSB = leftmost pixel, 1 = lit.
 * dst : landscape frame, 128 px wide, rows of 16 bytes, MSB = leftmost pixel, 1 = lit.
 * flip: false -> portrait top is at landscape x = 0   (lx = py,       ly = 31 - px)
 *       true  -> rotated the other way (180 deg)      (lx = 127 - py, ly = px)
 */
void eclipse_compose(uint8_t dst[ECLIPSE_FRAME_BYTES], const uint8_t src[ECLIPSE_FRAME_BYTES],
                     const struct eclipse_hud *hud, bool flip);
