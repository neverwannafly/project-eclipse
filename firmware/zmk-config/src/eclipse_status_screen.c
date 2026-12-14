/*
 * Project Eclipse 42 - animated custom status screen for ZMK (SSD1306 128x32).
 *
 *   left / central half  : rocket flying through stars, battery %, active layer name
 *   right / peripheral   : ringed planet with orbiting moon, battery %, link state
 *
 * How it works (one sentence per step):
 *   1. png2c.py turned the PNG frames into `lv_img_dsc_t` images (portrait 32x128).
 *   2. An lv_timer fires CONFIG_ECLIPSE_OLED_FPS times per second.
 *   3. Each tick copies the next frame, paints the HUD, rotates it to the panel's
 *      128x32 landscape layout (eclipse_compose.c) into ONE screen-sized image.
 *   4. LVGL redraws that image; ZMK flushes it to the OLED over I2C.
 *   5. When ZMK says the keyboard is idle/asleep, the timer is paused (and ZMK
 *      blanks the panel), so the animation costs no power while you are away.
 *
 * Written against ZMK v0.3 (Zephyr 3.5, LVGL 8.3). A few #if blocks map names to
 * LVGL 9 for ZMK main / v0.4, but that path has NOT been compiled.
 */

#include <zephyr/kernel.h>
#include <zephyr/logging/log.h>
LOG_MODULE_DECLARE(zmk, CONFIG_ZMK_LOG_LEVEL);

#include <string.h>

#include <lvgl.h>

#include <zmk/display.h>
#include <zmk/display/status_screen.h>
#include <zmk/event_manager.h>
#include <zmk/events/activity_state_changed.h>
#include <zmk/activity.h>

#if IS_ENABLED(CONFIG_ZMK_BATTERY_REPORTING)
#include <zmk/battery.h>
#include <zmk/events/battery_state_changed.h>
#endif

#define ECLIPSE_IS_CENTRAL (!IS_ENABLED(CONFIG_ZMK_SPLIT) || IS_ENABLED(CONFIG_ZMK_SPLIT_ROLE_CENTRAL))

#if ECLIPSE_IS_CENTRAL
#include <zmk/keymap.h>
#include <zmk/events/layer_state_changed.h>
#elif IS_ENABLED(CONFIG_ZMK_SPLIT_BLE)
#include <zmk/split/bluetooth/peripheral.h>
#include <zmk/events/split_peripheral_status_changed.h>
#endif

#include "art/eclipse_art.h"
#include "eclipse_compose.h"

/* ---- LVGL 8 / 9 name mapping ------------------------------------------- */
#if LVGL_VERSION_MAJOR >= 9
#define eclipse_img_create lv_image_create
#define eclipse_img_set_src lv_image_set_src
#define eclipse_img_cache_drop(src) lv_image_cache_drop(src)
#else
#define eclipse_img_create lv_img_create
#define eclipse_img_set_src lv_img_set_src
#define eclipse_img_cache_drop(src) lv_img_cache_invalidate_src(src)
#endif

/* ---- which animation plays on this half -------------------------------- */
#if IS_ENABLED(CONFIG_ECLIPSE_OLED_ART_PLANET)
#define ART_FRAMES planet_frames
#define ART_COUNT PLANET_FRAME_COUNT
#else
#define ART_FRAMES rocket_frames
#define ART_COUNT ROCKET_FRAME_COUNT
#endif

#define PALETTE_BYTES ECLIPSE_ART_PALETTE_BYTES

/* One screen-sized, mutable, 1-bit indexed image: 8-byte palette + 128x32 bits. */
static uint8_t screen_map[PALETTE_BYTES + ECLIPSE_FRAME_BYTES];

static lv_img_dsc_t screen_dsc = {
#if LVGL_VERSION_MAJOR >= 9
    .header.magic = LV_IMAGE_HEADER_MAGIC,
    .header.cf = LV_COLOR_FORMAT_I1,
    .header.stride = ECLIPSE_LANDSCAPE_W / 8,
#else
    .header.cf = LV_IMG_CF_INDEXED_1BIT,
    .header.always_zero = 0,
    .header.reserved = 0,
#endif
    .header.w = ECLIPSE_LANDSCAPE_W,
    .header.h = ECLIPSE_LANDSCAPE_H,
    .data_size = sizeof(screen_map),
    .data = screen_map,
};

static lv_obj_t *screen_img;
static lv_timer_t *anim_timer;
static uint8_t frame_index;

/* HUD state. Only touched from the display work queue (see ZMK_DISPLAY_WIDGET_LISTENER). */
static int hud_battery = -1;
static char hud_bottom[8] = "";

static void redraw(void) {
    const lv_img_dsc_t *src = ART_FRAMES[frame_index];
    const struct eclipse_hud hud = {
        .enabled = IS_ENABLED(CONFIG_ECLIPSE_OLED_HUD),
        .battery = hud_battery,
        .bottom = hud_bottom,
    };

    eclipse_compose(&screen_map[PALETTE_BYTES], &src->data[PALETTE_BYTES], &hud,
                    IS_ENABLED(CONFIG_ECLIPSE_OLED_FLIP));
    if (screen_img != NULL) {
        eclipse_img_cache_drop(&screen_dsc);
        lv_obj_invalidate(screen_img);
    }
}

static void anim_tick(lv_timer_t *timer) {
    ARG_UNUSED(timer);
    frame_index = (uint8_t)((frame_index + 1) % ART_COUNT);
    redraw();
}

/* ---- battery ------------------------------------------------------------ */
#if IS_ENABLED(CONFIG_ZMK_BATTERY_REPORTING)
struct eclipse_battery_state {
    uint8_t level;
};

static void battery_update_cb(struct eclipse_battery_state state) {
    hud_battery = state.level;
    redraw();
}

static struct eclipse_battery_state battery_get_state(const zmk_event_t *eh) {
    const struct zmk_battery_state_changed *ev = as_zmk_battery_state_changed(eh);
    return (struct eclipse_battery_state){
        .level = (ev != NULL) ? ev->state_of_charge : zmk_battery_state_of_charge(),
    };
}

ZMK_DISPLAY_WIDGET_LISTENER(eclipse_battery, struct eclipse_battery_state, battery_update_cb,
                            battery_get_state)
ZMK_SUBSCRIPTION(eclipse_battery, zmk_battery_state_changed);
#endif

/* ---- bottom word: layer name (central) or link state (peripheral) -------- */
#if ECLIPSE_IS_CENTRAL
struct eclipse_layer_state {
    const char *name;
    uint8_t index;
};

static void layer_update_cb(struct eclipse_layer_state state) {
    if (state.name != NULL && state.name[0] != '\0') {
        strncpy(hud_bottom, state.name, sizeof(hud_bottom) - 1);
    } else {
        hud_bottom[0] = 'L';
        hud_bottom[1] = (char)('0' + (state.index % 10));
        hud_bottom[2] = '\0';
    }
    hud_bottom[sizeof(hud_bottom) - 1] = '\0';
    redraw();
}

static struct eclipse_layer_state layer_get_state(const zmk_event_t *eh) {
    ARG_UNUSED(eh);
    zmk_keymap_layer_index_t index = zmk_keymap_highest_layer_active();
    return (struct eclipse_layer_state){
        .name = zmk_keymap_layer_name(zmk_keymap_layer_index_to_id(index)),
        .index = index,
    };
}

ZMK_DISPLAY_WIDGET_LISTENER(eclipse_layer, struct eclipse_layer_state, layer_update_cb,
                            layer_get_state)
ZMK_SUBSCRIPTION(eclipse_layer, zmk_layer_state_changed);

#elif IS_ENABLED(CONFIG_ZMK_SPLIT_BLE)
struct eclipse_link_state {
    bool connected;
};

static void link_update_cb(struct eclipse_link_state state) {
    strcpy(hud_bottom, state.connected ? "LINK" : "WAIT");
    redraw();
}

static struct eclipse_link_state link_get_state(const zmk_event_t *eh) {
    ARG_UNUSED(eh);
    return (struct eclipse_link_state){.connected = zmk_split_bt_peripheral_is_connected()};
}

ZMK_DISPLAY_WIDGET_LISTENER(eclipse_link, struct eclipse_link_state, link_update_cb,
                            link_get_state)
ZMK_SUBSCRIPTION(eclipse_link, zmk_split_peripheral_status_changed);
#endif

/* ---- pause the animation while the keyboard is idle ----------------------- */
struct eclipse_activity_state {
    bool active;
};

static void activity_update_cb(struct eclipse_activity_state state) {
    if (anim_timer == NULL) {
        return;
    }
    if (state.active) {
        lv_timer_resume(anim_timer);
    } else {
        lv_timer_pause(anim_timer);
    }
}

static struct eclipse_activity_state activity_get_state(const zmk_event_t *eh) {
    const struct zmk_activity_state_changed *ev = as_zmk_activity_state_changed(eh);
    enum zmk_activity_state s = (ev != NULL) ? ev->state : zmk_activity_get_state();
    return (struct eclipse_activity_state){.active = (s == ZMK_ACTIVITY_ACTIVE)};
}

ZMK_DISPLAY_WIDGET_LISTENER(eclipse_activity, struct eclipse_activity_state, activity_update_cb,
                            activity_get_state)
ZMK_SUBSCRIPTION(eclipse_activity, zmk_activity_state_changed);

/* ---- entry point called by ZMK's display code (app/src/display/main.c) ---- */
lv_obj_t *zmk_display_status_screen(void) {
    lv_obj_t *screen = lv_obj_create(NULL);

    /* palette comes from the generated art, so INVERT stays in one place */
    memcpy(screen_map, ART_FRAMES[0]->data, PALETTE_BYTES);
    frame_index = 0;
    redraw();

    screen_img = eclipse_img_create(screen);
    eclipse_img_set_src(screen_img, &screen_dsc);
    lv_obj_align(screen_img, LV_ALIGN_TOP_LEFT, 0, 0);

    anim_timer = lv_timer_create(anim_tick, 1000 / CONFIG_ECLIPSE_OLED_FPS, NULL);

#if IS_ENABLED(CONFIG_ZMK_BATTERY_REPORTING)
    eclipse_battery_init();
#endif
#if ECLIPSE_IS_CENTRAL
    eclipse_layer_init();
#elif IS_ENABLED(CONFIG_ZMK_SPLIT_BLE)
    eclipse_link_init();
#endif
    eclipse_activity_init();

    return screen;
}
