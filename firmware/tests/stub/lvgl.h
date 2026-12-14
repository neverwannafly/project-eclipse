/* Minimal LVGL 8 stand-in so the generated frame files compile on a laptop. Test only. */
#pragma once
#include <stdint.h>
#define LVGL_VERSION_MAJOR 8
#define LV_IMG_CF_INDEXED_1BIT 7
typedef struct {
    struct {
        uint32_t cf : 5;
        uint32_t always_zero : 3;
        uint32_t reserved : 2;
        uint32_t w : 11;
        uint32_t h : 11;
    } header;
    uint32_t data_size;
    const uint8_t *data;
} lv_img_dsc_t;
