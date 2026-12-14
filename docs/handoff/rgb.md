# RGB handoff (Rev B.2: lights part of the main build)

Owner: RGB agent. `docs/SPEC.md` still says "no RGB". I did not edit it (orchestrator-owned); this file records the change.

## Files changed
- `guide/index.html`. The changes, in guide order:
  - Cover: spec row, tagline, "the look" paragraph (inspired by commercial RGB Cornes, no affiliation), budget, and journey cards.
  - New §1.8 "the lights".
  - Ch 5: a 9th big mistake; Stage 3 LED rows plus a "why" box; an optional accent-caps row; a "light with blank black caps" box; the battery note; the budget and levers.
  - Ch 7: a "TODO: case revision pending" callout (`#case-todo`).
  - Ch 8: §8.2 LED footprints, and a new **§8.5 LED group** (`#ch-8-leds`) with a safety box, an SVG diagram (reverse mount + chain order), orientation, solder-in-chain-order with tests, and a dead-LED fix-box. The later groups are renumbered 8.6 to 8.8, with all cross-refs updated.
  - Ch 9: the ADJ text, plus a new **§9.7** (`#ch-9-rgb`, `#runtime`, `#vcc-check`) with the keys, settings, the EXT_POWER reasoning, a runtime table, usage habits, the clone VCC check and a current safety box.
  - Ch 10: an LED check before the switches, accent caps, a foam note, and a "what you see" update.
  - Ch 11: 6 troubleshooting rows and 2 acceptance tests.
  - Ch 13: the vendor folders are now described as git-ignored, with fetch commands; glossary entries for addressable LED, chain, reverse-mount and VCC/EXT_POWER; sources; honesty items; and the CAD check count fixed (53 changed to 62 per variant).
  - CSS: `.k.rgb` and `.k-sw.rgb`.
- `guide/tools/build_keymap.py`: legends for `&rgb_ug` and `&ext_power`, the ADJ hint, and the legend swatch. The keymap block was regenerated.
- `guide/Eclipse-42-RevB.pdf`: re-exported. It is now 77 A4 pages (it was 85).
  - Content is complete. I checked sampled pages and the text positions.
  - The page count dropped because tables now break across pages instead of leaving gaps.
- `firmware/zmk-config/config/corne.conf`: an RGB block.
- `firmware/zmk-config/config/corne.keymap`:
  - includes `rgb.h` and `ext_power.h`;
  - adds the RGB and VCC keys on ADJ;
  - adds `&led_strip { chain-length = <27>; };` at the end.
- `firmware/zmk-config/scripts/check_keymap.py`: `&rgb_ug` added to PARAMS, and `&rgb_ug` / `&ext_power` commands are validated. A negative test catches `RGB_HUX` and `EP_UP`.
- `firmware/zmk-config/README.md`: ADJ cheat sheet, plus a new "RGB lights" section.
- `firmware/prebuilt/eclipse_corne_left.uf2`, `eclipse_corne_right.uf2`, `SHA256SUMS`, `README.md`: rebuilt.
- `bom/bom.csv`: 2 LED rows (stage 3) and 1 optional accent-caps row (stage 4). Now 40 item lines, all 10 columns.
- `bom/ORDER-PLAN.md`: a Stage 3 LED table, the accent-caps row and the budget (≈ ₹14,610–21,050).

## ADJ layer (new keys)
- Right hand, Base positions:
  - H: RGB_TOG
  - J / M: EFF / EFR
  - K / ,: HUI / HUD
  - L / .: SAI / SAD
  - ; / /: BRI / BRD
  - O / P: SPD / SPI
- Left hand:
  - F: `&ext_power EP_OFF` ("VCC off")
  - G: `EP_ON`
- The EP state is persisted by ZMK. After EP_ON, the OLED needs a reset.

## Verified (from primary files)
- **The PCB has underglow.** The v3-final `corne-cherry.kicad_pcb` panel has 42 `kbd:YS-SK6812MINI-E` and 12 `LED_SMD:LED_WS2812B_PLCC4_5.0x5.0mm` footprints, all on B.Cu. Per half that is **21 per-key + 6 underglow = 27**.
  - The underglow refs are LED1–6 (left) and LED28–33 (right).
  - foostan's build guide lists SK6812MINI-E ×42 (backlight) and WS2812B ×12 ("Undergrow", shining toward the back).
- **One chain per half, underglow first.**
  - Pad 4 = DIN, pad 2 = DOUT.
  - Left: LED3→2→1→4→5→6, then the per-key snake: Space, B, G, T, R, F, V, Lower, GUI, C, D, E, W, S, X, Z, A, Q, Tab, Ctrl, Shift.
  - Right: the mirror image.
  - **Without all 6 WS2812B fitted, the per-key LEDs get no data.** No jumpers or bypass pads exist.
- **Data and power.**
  - Data net `LED` / `LED_r` goes to ProMicro_v3 pad 1 (TX = P0.06).
  - LED VDD is on the `VCC` net (the same as the OLED VCC).
  - ZMK v0.3 `corne/boards/nice_nano_v2.overlay` uses SPI3 MOSI P0.06 with a default chain length of 10.
- **The per-key footprint has a cutout** (Edge.Cuts 3.6 × 3.1 mm), so the LEDs are reverse-mounted.
  - The LED centre is +4.75 mm (toward the user) from the switch centre, opposite the switch pins.
- **Orientation and temperature** follow the build guide: match the notched/marked corner to the silkscreen mark; ~320 °C is "ok" for SK6812MINI-E. The guide recommends ~300 °C.
- **The build guide's order** is diodes → LEDs → TRRS/reset/OLED socket → ProMicro → OLED → hot-swap. I deliberately moved the LEDs after the controller sockets, so the chain can be tested with live firmware, and kept them before the hot-swap sockets.
- **ZMK v0.3 source** (`rgb_underglow.c`, `ext_power_generic.c`, `pm.c`, Kconfig):
  - RGB-off cuts EXT_POWER when `CONFIG_ZMK_RGB_UNDERGLOW_EXT_POWER=y` (the default).
  - Deep sleep suspends EXT_POWER regardless.
  - BRT_START must be ≤ BRT_MAX. Brightness is scaled `MIN + (MAX-MIN)*b/100`.
  - ZMK docs (`features/displays.md`) say displays stay blank after an ext-power cutoff (#674). **That is why I set `EXT_POWER=n`.**
- **Firmware build: OK.** It used the Docker volume `eclipse-zmk-ws` and the same commands as `firmware/scripts/docker_build.sh`, with output to the scratchpad first.

  | Half | FLASH | RAM |
  |---|---|---|
  | left | 332,312 B (41.0 %) | 72,134 B |
  | right | 266,576 B (32.9 %) | 40,804 B |

  - `.config` shows `ZMK_RGB_UNDERGLOW=y`, `WS2812_STRIP_SPI=y`, `BRT_MAX=40`, `BRT_START=25`, `HUE_START=200`, `AUTO_OFF_IDLE=y`, and EXT_POWER control not set.
  - The devicetree has `chain-length = <0x1b>` (27).
  - The settings_reset and breadboard UF2s were rebuilt with identical hashes, so the build is reproducible.
  - The only warnings come from ZMK itself: a deprecated GPREGRET symbol, a ZMK_USB Kconfig note on the right half, and keymap.c array-bounds warnings in settings_reset.
  - No other Docker containers were touched.
- `check_keymap.py`: ALL GOOD. The guide has 0 broken anchors and no duplicate ids, all local src/href resolve, and the tags balance. I looked at screenshots of §8.5, §9.7, the ADJ keymap and Stage 3 (light and dark); the overlapping SVG labels were fixed.

## Assumed / estimated (not verified)
- **LED prices in India**: no listing was seen. SK6812MINI-E 50 pcs is ₹500–1,000 E; LCSC C5149201 shows about $0.05–0.09 each (search snippet only). WS2812B 20 pcs is ₹160–300 E.
- **Runtime table (estimates).** Assumptions: LED quiescent 0.5–1 mA each; about 1–2 mA extra per LED when lit at 10 %; the rest of the board 2–5 mA awake. Per half:

  | State | Current |
  |---|---|
  | lights at 10 % | 35–75 mA |
  | lights at the 40 % cap | 120–400 mA |
  | dark, VCC on | 17–32 mA |
  | VCC off | 0.5–2 mA |

  Run times for the recommended 900–1,000 mAh 603048/603050 cell (Rev C) and the old 400 mAh cell are in the guide table: lights at 10 % ≈ 12–29 h, 40 % cap ≈ 2.3–8 h, lights off + VCC on ≈ 28–59 h, VCC off ≈ 2.5–12 weeks (capacity ÷ current, estimates).
- **LEOBOG Reaper top housing**: listed as PC by Epomaker/keeb-finder, so presumably clear or milky. Not seen; the guide tells the reader to look.
- **WS2812B at 3.3 V VCC** usually works but is below some datasheets' minimum. Flagged in the honesty list.
- **"Each half idles independently"** for AUTO_OFF_IDLE is my reading of the source, not observed.
- **Underglow in the opaque tray** mostly lights the interior. That is an expectation.

## Open TODOs
1. ~~**Case revision**~~ **Done (CAD Rev C, see `docs/handoff/case-revC.md`)**: 603048 cell (~900 mAh, max 31 × 52 × 6.5 mm), option A clear-acrylic sandwich and option B printed case with a translucent light ring. `#case-todo` is now the "Why the case changed" box in Chapter 7.
2. **Renders and the 3D demo show no LEDs.** A render refresh with lit LEDs would help.
3. `docs/handoff/firmware.md` (the firmware agent's file) still shows the old ADJ cheat sheet. The authoritative copies are `corne.keymap` and `zmk-config/README.md`.
4. Breadboard diagrams 07 and PINOUT.md still say the LED net is "unused here".
5. Real-hardware checks:
   - LED orientation photos against the silkscreen;
   - measured currents, to replace the runtime estimates;
   - the clone VCC-switch check;
   - whether `EP_OFF` persisting confuses users.
6. Step ticks are saved by per-chapter index. The new steps in Ch 8, 9 and 10 shift any previously saved ticks in those chapters. This only matters if the reader had already ticked steps there.
