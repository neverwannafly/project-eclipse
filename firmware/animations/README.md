# OLED animation assets

| Path | What |
|---|---|
| `src/gen_frames.py` | draws all frames procedurally (fixed seeds, reproducible) |
| `src/hud.py` | screen layout + 5×7 font + battery icon (mirrored in `zmk-config/src/eclipse_compose.c`) |
| `frames/rocket_00..23.png`, `frames/planet_00..23.png` | 1-bit 32×128 portrait frames (white = lit) |
| `frames/font5x7.png/.txt` | HUD font sheet |
| `png2c.py` | PNG → C: Arduino PROGMEM headers + LVGL `lv_img_dsc_t` sources |
| `preview/*.gif`, `*_sheet.png`, `*_still_8x.png` | previews for the guide |

Regenerate everything (from `firmware/`):
```sh
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python pillow numpy   # once
.venv/bin/python animations/src/gen_frames.py
.venv/bin/python animations/png2c.py
sh tests/run_tests.sh
```
Layout (portrait rows): 0–9 HUD top (battery), 10 dotted line, 11–116 art,
117 dotted line, 118–127 HUD bottom (layer / link). 24 frames at 8 fps = 3 s loop.
