/*
 * Project Eclipse - frame compositor. See eclipse_compose.h.
 * Layout constants mirror firmware/animations/src/hud.py.
 */
#include "eclipse_compose.h"

#include <string.h>

#include "eclipse_font.h"

#define PW ECLIPSE_PORTRAIT_W
#define PH ECLIPSE_PORTRAIT_H
#define PSTRIDE (PW / 8)

#define TOP_BAND_FIRST 0
#define TOP_BAND_LAST 9
#define BOT_BAND_FIRST 118
#define BOT_BAND_LAST 127
#define TEXT_Y_TOP 2
#define TEXT_Y_BOT 120

static uint8_t work[ECLIPSE_FRAME_BYTES]; /* portrait scratch buffer */

static void px_set(int x, int y) {
    if (x < 0 || x >= PW || y < 0 || y >= PH) {
        return;
    }
    work[y * PSTRIDE + (x >> 3)] |= (uint8_t)(0x80 >> (x & 7));
}

static void clear_rows(int first, int last) {
    memset(&work[first * PSTRIDE], 0, (size_t)(last - first + 1) * PSTRIDE);
}

static int text_width(const char *s) {
    int n = (int)strlen(s);
    return n == 0 ? 0 : n * ECLIPSE_FONT_ADVANCE - 1;
}

static void draw_char(int x0, int y0, char c) {
    if (c >= 'a' && c <= 'z') {
        c = (char)(c - 'a' + 'A');
    }
    if (c < ECLIPSE_FONT_FIRST || c > ECLIPSE_FONT_LAST) {
        c = '?';
    }
    const uint8_t *g = eclipse_font5x7[c - ECLIPSE_FONT_FIRST];
    for (int gy = 0; gy < ECLIPSE_FONT_H; gy++) {
        for (int gx = 0; gx < ECLIPSE_FONT_W; gx++) {
            if (g[gy] & (0x10 >> gx)) {
                px_set(x0 + gx, y0 + gy);
            }
        }
    }
}

static void draw_text(int x0, int y0, const char *s) {
    for (int i = 0; s[i] != '\0'; i++) {
        draw_char(x0 + i * ECLIPSE_FONT_ADVANCE, y0, s[i]);
    }
}

/* 10x7 battery: outline 9x7, nub 1x3, up to 5 fill columns (x = 2..6). */
static void draw_battery(int x0, int y0, int level) {
    for (int x = 0; x < 9; x++) {
        px_set(x0 + x, y0);
        px_set(x0 + x, y0 + 6);
    }
    for (int y = 0; y < 7; y++) {
        px_set(x0, y0 + y);
        px_set(x0 + 8, y0 + y);
    }
    for (int y = 2; y <= 4; y++) {
        px_set(x0 + 9, y0 + y);
    }
    if (level < 0) {
        return;
    }
    if (level > 100) {
        level = 100;
    }
    int cols = (level + 10) / 20;
    if (cols > 5) {
        cols = 5;
    }
    for (int x = 2; x < 2 + cols; x++) {
        for (int y = 2; y <= 4; y++) {
            px_set(x0 + x, y0 + y);
        }
    }
}

static void draw_hud(const struct eclipse_hud *hud) {
    char pct[4];
    char bottom[6];

    clear_rows(TOP_BAND_FIRST, TOP_BAND_LAST);
    clear_rows(BOT_BAND_FIRST, BOT_BAND_LAST);

    draw_battery(0, TEXT_Y_TOP, hud->battery);
    if (hud->battery < 0) {
        strcpy(pct, "--");
    } else {
        int v = hud->battery > 100 ? 100 : hud->battery;
        /* tiny itoa, avoids pulling printf into the display thread */
        int i = 0;
        if (v >= 100) {
            pct[i++] = '1';
            pct[i++] = '0';
            pct[i++] = '0';
        } else {
            if (v >= 10) {
                pct[i++] = (char)('0' + v / 10);
            }
            pct[i++] = (char)('0' + v % 10);
        }
        pct[i] = '\0';
    }
    draw_text(PW - text_width(pct), TEXT_Y_TOP, pct);

    if (hud->bottom != NULL) {
        strncpy(bottom, hud->bottom, 5);
        bottom[5] = '\0';
        draw_text((PW - text_width(bottom)) / 2, TEXT_Y_BOT, bottom);
    }
}

void eclipse_compose(uint8_t dst[ECLIPSE_FRAME_BYTES], const uint8_t src[ECLIPSE_FRAME_BYTES],
                     const struct eclipse_hud *hud, bool flip) {
    memcpy(work, src, ECLIPSE_FRAME_BYTES);
    if (hud != NULL && hud->enabled) {
        draw_hud(hud);
    }

    memset(dst, 0, ECLIPSE_FRAME_BYTES);
    const int lstride = ECLIPSE_LANDSCAPE_W / 8;
    for (int py = 0; py < PH; py++) {
        for (int px = 0; px < PW; px++) {
            if (!(work[py * PSTRIDE + (px >> 3)] & (0x80 >> (px & 7)))) {
                continue;
            }
            int lx, ly;
            if (flip) {
                lx = (ECLIPSE_LANDSCAPE_W - 1) - py;
                ly = px;
            } else {
                lx = py;
                ly = (ECLIPSE_LANDSCAPE_H - 1) - px;
            }
            dst[ly * lstride + (lx >> 3)] |= (uint8_t)(0x80 >> (lx & 7));
        }
    }
}
