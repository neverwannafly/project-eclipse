/* Host test: run eclipse_compose() on every frame and print the landscape result
 * as hex, one frame per line, for compare_compose.py to check against Python. */
#include <stdio.h>
#include <string.h>

#include "art/eclipse_art.h"
#include "eclipse_compose.h"

static void dump(const lv_img_dsc_t *const *frames, int n, int battery, const char *text,
                 int flip) {
    static uint8_t out[ECLIPSE_FRAME_BYTES];
    for (int i = 0; i < n; i++) {
        struct eclipse_hud hud = {.enabled = 1, .battery = battery, .bottom = text};
        if (frames[i]->header.w != 32 || frames[i]->header.h != 128 ||
            frames[i]->data_size != 8 + ECLIPSE_FRAME_BYTES) {
            fprintf(stderr, "bad frame header %d\n", i);
            return;
        }
        eclipse_compose(out, frames[i]->data + ECLIPSE_ART_PALETTE_BYTES, &hud, flip);
        for (int b = 0; b < ECLIPSE_FRAME_BYTES; b++) {
            printf("%02x", out[b]);
        }
        printf("\n");
    }
}

int main(void) {
    printf("# rocket 87 BASE noflip\n");
    dump(rocket_frames, ROCKET_FRAME_COUNT, 87, "BASE", 0);
    printf("# planet 100 LINK flip\n");
    dump(planet_frames, PLANET_FRAME_COUNT, 100, "LINK", 1);
    printf("# rocket -1 lower noflip\n");
    dump(rocket_frames, 1, -1, "lower", 0);
    printf("# planet 5 WAITING noflip\n");
    dump(planet_frames, 1, 5, "WAITING", 0);
    return 0;
}
