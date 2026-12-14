# Handoff: case Rev C + option A sandwich (for the render agent)

The CAD agent wrote this after the battery revision for the RGB build. Nothing here has been printed, cut or test-fitted.
Every number is a CAD design value. Build: `sh cad/run_all.sh` (rc 0; 78 + 78 + 54 checks, 0 failed).

## What changed and why
- The battery is now a **603048** LiPo (6 x 30 x 48 mm, ~900 mAh) per half, up from the 4 mm, ~400 mAh 402030 class.
  With the lights at 10 % the estimate is 12-29 h per half.
- The cell had to fit between two underglow LED columns (a 33.0 mm free strip), so a 34 mm-wide 603450 is ruled out.
- **Option A, "sandwich" (recommended first build):** `cad/out/sandwich/`.
  - Official Corne plate outlines, MIT licence.
  - 3 mm **clear** acrylic bottom plate.
  - M2 x 15 standoffs.
  - The battery sits on the bottom plate under key column 2.
- **Option B, Rev C printed case:** `cad/out/standard-headers/` (recommended) and `cad/out/lowprofile/`.
  - Same style as B.1, 2.0 mm taller.
  - Battery pocket under key column 4.
  - The tray is split into an opaque **tub** (`tray-*`) and a translucent **light ring** (`ring-*`).

## Files to load
| Build | GLB | Manifest | Parts |
|---|---|---|---|
| Option B, standard headers (default) | `cad/out/standard-headers/assembly.glb` (also copied to `cad/out/assembly.glb`) | `assembly.json` next to it | 174 nodes |
| Option B, low-profile | `cad/out/lowprofile/assembly.glb` | `assembly.json` | 174 nodes |
| Option A, sandwich (standard-headers stack) | `cad/out/sandwich/assembly.glb` | `assembly.json` | 176 nodes |

**Axes in the GLB:** glTF Y-up, mm, already placed. gx = X, gy = Z (height), gz = -Y of the STL/CAD axes. In `geometry.json` terms
that means gz = +y (toward the user).

**Right half:** the right half is already mirrored and placed in the GLB:
- Rev C: `demo_mirror_x` 161.251.
- Sandwich: see `demo_mirror_x` in its `assembly.json`.

**Manifest:** each manifest entry has `name`, `kind`, `half`, `group`, `color`, `opacity` and `material`.
- New: every LED, keycap and stem node also carries **`bbox_cad`**, its own placed box in CAD axes (X, Y away from user, Z up).
  That field is needed because those nodes share one STL file in `assembly/`.

## GLB node names

**Option B (Rev C), `-L` / `-R` suffix per half:**
- Case: `tray-L/R` (opaque tub, z 0-6.8), **`ring-L/R` (translucent, opacity 0.45, z 6.8-14.4)**, `frame-L/R`, `plate-L/R`,
  `oled-cover-L/R` (smoked).
- Placeholders: `pcb`, `socket`, `switch-housing`, `controller`, `usb-c`, `header`, `oled-pcb`, `oled-glass`, `oled-screen`
  (emissive), `battery` (603050 demo cell 30 x 50 x 6), `power-switch`, `gasket`, `foot`. Each has the `-L/-R` suffix.
- Per key: `keycap-<keyid>`, `stem-<keyid>`, **`led-key-<keyid>`** (`keyid` such as `L_R0C0` or `R_R2C9`, same ids as `keys_left/right` in geometry.json).
- Underglow: **`led-ug-L1` ... `led-ug-L6`, `led-ug-R1` ... `led-ug-R6`** (the number is the KiCad ref LED1-6; the right half mirrors LED28-33).

**Option A (sandwich), `-L` / `-R` suffix per half:**
- `bottom-plate` (**clear acrylic, opacity 0.25**), `switch-plate` (FR4/metal, opaque), `oled-cover` (smoked acrylic 2 mm).
- `battery-stop-rear`, `battery-stop-front` and `switch-holder` are clear PETG prints (translucent).
- `standoff` is brass, the 7 per half merged into one node.
- The same placeholders and `keycap-*`, `stem-*`, `led-key-*` and `led-ug-*` nodes as option B. There are no tray, ring, frame or gasket nodes.

## LED positions (left half; right = mirror)
- Source: KiCad `corne-cherry.kicad_pcb` v3-final. All LEDs are on B.Cu.
- They are listed in `geometry.json` as `leds_underglow_left` and `leds_perkey_left` (with z values) and in `geometry-sandwich.json`.

**Underglow (WS2812B 5050, 5 x 5 x 1.6 mm, under the PCB, emitting DOWN):**
- Positions (x, y in mm):
  - LED1 (27.92, 25.51)
  - LED2 (65.92, 18.39)
  - LED3 (103.92, 23.14)
  - LED4 (27.92, 44.51)
  - LED5 (65.92, 56.39)
  - LED6 (103.92, 61.14)
- These are three columns, under key columns 1, 3 and 5.
- z (body): Rev C 8.7-10.3 (PCB bottom 10.3); sandwich 11.3-12.9 (PCB bottom 12.9).

**Per-key (SK6812MINI-E, reverse-mounted in a PCB cut-out, lens UP into the switch housing):**
- Each centre is **4.75 mm toward the user from its switch centre**, in the key's own rotated frame. That means:
  - the 15 deg thumb (L_R3C4) has its LED offset along its rotated axis;
  - the -60 deg 1.5u thumb (L_R3C5) likewise.
- Positions (x, y in mm):
  - L_R0C0 (8.92, 20.76), L_R0C1 (27.92, 20.76), L_R0C2 (46.92, 16.01), L_R0C3 (65.92, 13.64), L_R0C4 (84.92, 16.01), L_R0C5 (103.92, 18.39)
  - L_R1C* = the R0 values with y + 19.00
  - L_R2C* = the R0 values with y + 38.00
  - Thumbs: L_R3C3 (75.42, 73.64), L_R3C4 (95.19, 76.22, rot 15), L_R3C5 (122.78, 77.76, rot -60)
- z (body, EST): Rev C 9.7-11.8; sandwich 12.3-14.4.
- Light escapes around the black caps (the caps are not shine-through).

**Data chain order per half** (from `docs/handoff/rgb.md`):
- First LED3 → LED2 → LED1 → LED4 → LED5 → LED6.
- Then the per-key LEDs: Space (R3C5), B (R2C5), G (R1C5), T (R0C5), R (R0C4), F (R1C4), V (R2C4), Lower (R3C4), GUI (R3C3), C (R2C3), D (R1C3), E (R0C3), W, S, X (C2), Z, A, Q (C1), Tab, Ctrl, Shift (C0).
- 27 LEDs per half in total.

## Battery placement
| Build | Centre (x, y) | Footprint | z | Under |
|---|---|---|---|---|
| Rev C (option B) | (84.92, 31.5) | pocket 31.5 x 52.5, demo cell 30 x 50 | cell 1.0-7.0 on the pocket floor (max 7.5); socket bottoms 8.5 | key column 4 (R/F/V), between LED columns x 65.9 and 103.9 |
| Sandwich (option A) | (46.92, 33.125) | area 31.5 x 50.75, demo cell 30 x 48 | cell 3.5-9.5 on 0.5 mm tape on the acrylic; socket bottoms 11.1 | key column 2 (W/S/X), between LED columns x 27.9 and 65.9 |

The battery never covers an underglow LED in either build: the CAD checks need a gap of at least 0.5 mm, and the actual minimum is 0.75 mm.

## Other placements worth showing
- **Slide switch:**
  - Rev C: in the tub's rear wall above the T key (101.98, 0.5), z 5.15.
  - Sandwich: in `switch-holder` at the inner edge, y 40, lever facing x ≈ 133.6 (sticks out 1.5-4 mm).
- **Battery wires:**
  - Rev C: through the 2.2 mm hole at (116.68, 54.49), into the tower space.
  - Sandwich: through the J1 NPTH holes at (124.45, 54.52) and (131.45, 54.52).
- **Sandwich standoffs** at the PCB 4.3 mm holes: (94.39, 22.00), (61.58, 61.75), (108.14, 69.37), (18.42, 44.51), (18.42, 25.51).
  The cover standoffs are at (116.68, 54.49) and (131.11, 63.01).

## Clear / translucent parts (for materials)
| Part | Material | Suggested look |
|---|---|---|
| `ring-L/R` | clear/translucent PETG, 100 % infill | frosted, glows with the underglow colour from inside |
| `bottom-plate-L/R` | 3 mm clear cast acrylic | glass-like; the desk below picks up the underglow |
| `battery-stop-*`, `switch-holder-*` | clear PETG | frosted |
| `oled-cover-L/R` | smoked acrylic (1.5 mm in Rev C, 2 mm in the sandwich) | dark tinted glass |
| `tray-L/R` | opaque PETG (black, or white/grey for a brighter glow) | matte |

## Renders that are now out of date
- `guide/assets/render/*` (hero, exploded, internals) still show Rev B.1 and no LEDs.
- The guide caption on the exploded view says so.
- After re-rendering, consider adding a sandwich hero shot with the underglow on the desk.
