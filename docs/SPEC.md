# Project Eclipse 42 — Rev B master spec (orchestrator-owned)

You are one of several agents building a beginner build kit for a wireless split Corne keyboard.
This file is the single source of truth. Read it fully. Do NOT edit it; if you must deviate, explain in your handoff file.

Root: `/Users/shubham/project-eclipse` (all paths below are relative to it).

## The builder (our reader)
- Software engineer in India, uses a MacBook (macOS, Apple Silicon). Beginner at electronics and CAD.
- Owns: an Arduino-style embedded kit (assume Arduino Uno R3 clone, breadboard, jumpers, push buttons, resistors; maybe not diodes), a basic non-temperature-controlled soldering iron, a multimeter is NOT guaranteed.
- No 3D printer; a friend prints for them (so print files + a one-page "print card" for the friend are needed).
- Loves their AULA F75 (LEOBOG Reaper linear switches, gasket mount, creamy sound). Will NOT take switches from it.
- Wants: wireless (BLE) + USB-C, blank black keycaps, 42 keys (Corne 3x6+3), one small OLED per half playing its own animation (left: rocket, right: orbiting planet/moon), hot-swap, per-key RGB + underglow from the start (added 2026-12-14; look inspired by Parix Corne MX).
- Budget ceiling ₹15,000 including mistakes.

## Problems with Rev A we are fixing (do not repeat them)
1. Rev A made the beginner design a PCB from scratch → no tested board. **Rev B uses the open-source Corne Cherry v3 PCB (foostan/crkbd, MX hot-swap, OLED header, Pro Micro footprint)**, fabricated from its published files. Designing your own PCB becomes an *optional advanced* chapter ("redraw the Corne in KiCad, diff against the original").
2. Rev A's case was a 164×114 mm rectangle with ~1/3 empty plate → ugly slab. **Rev B case hugs the Corne outline** (offset ~4–6 mm around the PCB/key cluster), keeps the Corne's characteristic stepped/thumb shape, and places the controller+OLED where the Corne puts them (inner top, column 7 position, above the thumb cluster).
3. Rev A's plate bridge blocked the USB-C plug → Rev B has an open USB slot sized for a real cable overmould (≥ 12 × 7 mm, verify against nice!nano-clone USB height).
4. Rev A held the plate on with foam tape and had no bottom → Rev B: proper 2-part case (bottom tray + top frame or plate-in-tray), M2 brass heat-set inserts + M2 screws from the bottom, gasket strips (PORON / silicone) between plate tabs and case, bottom foam, rubber feet recesses.
5. Rev A's OLED animations were "a separate firmware task" → Rev B ships a real ZMK custom status screen module with rocket (left) and planet (right) animations, plus the asset pipeline.
6. Rev A keymap errors: braces were documented on N/M (actually ,/.), no BT_CLR, no OUT_TOG/USB-BLE switch, no bootloader key. Fix all.
7. Rev A had no "what to order when". Rev B has a staged order plan (below).
8. Rev A was jargon-dense. Rev B explains every term at first use, one action per step, a "what you should see" after each step, and a "if it doesn't work" box.

## Core hardware decisions (fixed)
- PCB: Corne Cherry v3 (crkbd, `corne-cherry` v3.x, hot-swap). Get geometry from https://github.com/foostan/crkbd (KiCad files). If cloning fails, use ZMK's corne physical layout / known Corne coordinates and say so.
- Controller: 2× "Pro Micro nRF52840, nice!nano v2 compatible" (sold in India; genuine nice!nano is import-only). Firmware board target = nice_nano v2 (ZMK). Mount with low-profile machine-pin sockets.
- Battery (Rev C, after RGB was added): one protected 3.7 V LiPo per half, **603048 class (6 × 30 × 48 mm, ~900 mAh; 603050 ≈ 1000 mAh OK if it fits)**, max 31 × 50 × 6.5 mm measured (option A) / 31 × 52 × 6.5 mm (option B). Chosen from the space under the PCB: hot-swap sockets protrude 1.8 mm and the underglow LED columns leave only a 33 mm strip, so a 34 mm-wide 603450 would cover an LED. Estimated runtime with lights at 10 %: 12–29 h per half; VCC off: weeks. (Rev B/B.1 used ≤ 4.5 mm 402030-class cells; superseded.) JST-PH 2.0 lead (polarity varies by seller: check with a meter), wired to controller B+/B− (or RAW/GND per board pinout) through a small SPDT slide switch on the positive lead. The Corne v3 PCB has no on-board power switch → describe the common "inline slide switch" mod and give the case a switch cutout.
- OLED: 0.91" SSD1306 128×32 I²C, 4-pin module (GND VCC SCL SDA — order varies; check), on the Corne OLED header. ZMK `corne` shield already supports it.
- Switches: LEOBOG Reaper (100-pack). Keycaps: blank black PBT DSA 1u ×40-ish + 2 ×1.5u — note the stock Corne v3 thumb is 1.5u on the inner thumb; confirm from PCB.
- Case (Rev C decision): two options, both fitting the 603048 cell.
  - **Option A, sandwich (recommended first build)**: official Corne v3 switch plate (JLCPCB FR4 `plates-top-gerber.zip`, or DXF/PETG), 5 × M2 × 15 hex standoffs (≤ 3.5 mm A/F) through the PCB's 4.3 mm holes, 3 mm CLEAR acrylic bottom plate (laser-cut DXF, outline from the official MIT plates) so the underglow shows, battery on the bottom plate under column 2 between two printed stops, slide switch in a printed holder at the inner edge, 2 mm smoked acrylic OLED cover on 2 × M2 × 15 standoffs (M2 × 12 for low-profile). Files: `cad/out/sandwich/`.
  - **Option B, Rev C printed case**: Rev B.1 style (tray + frame, OLED tower, gasket tabs) made 2.0 mm taller, battery pocket 31.5 × 52.5 mm under column 4, tray split into an opaque tub and a translucent PETG light ring (z 6.8–14.4) lit by the underglow. Both header variants kept (`standard-headers` recommended, `lowprofile`).
- Plate: 1.5 mm (FR4 1.6 mm OK for option A). Proto in printed PETG/PLA; final FR4 (option A) or laser-cut polycarbonate/FR4/aluminium (option B).
- Firmware: ZMK, config repo built on GitHub Actions, shield `corne_left`/`corne_right` + `nice_nano_v2` (also note the newer `nice_nano//zmk` board naming for ZMK main; build.yaml should pick one and comment the other).

## Learning path (chapters must follow this order)
1. **Breadboard first (Stage 1)** — on the Arduino Uno: one key → 3×3 matrix with diodes (ghosting demo without diodes) → OLED test with animation. Then on ONE nRF52840 clone on a breadboard: flash ZMK, a 2×2 or 2×3 breadboard "macropad" over USB, then over Bluetooth, then OLED via ZMK. This proves the toolchain before any PCB money is spent.
2. Paper fit test of the real Corne layout (1:1 print).
3. Order PCBs (JLCPCB how-to with exact settings).
4. Case: print fit coupon → print case parts → heat-set inserts.
5. Solder one half (diodes SMD SOD-123, hot-swap sockets, controller sockets, OLED header, battery + switch) with test after each group.
6. Firmware for the full keyboard + animations.
7. Assembly + gasket/foam tuning toward the F75 sound.
8. Troubleshooting + acceptance tests.
9. Optional advanced: redraw the PCB yourself in KiCad.
10. Reference: files index, sources.

## Staged order plan (India) — prices as found 2026-12, verify before buying
| Stage | When | Item | Where found (verify) |
|---|---|---|---|
| 0 | now | nothing; print paper template; friend prints coupon | – |
| 1 | week 1 | 10 tactile buttons, 10 1N4148 through-hole diodes, breadboard + jumpers (if not in kit), 2× 0.91" 128×32 I²C OLED (4-pin module, not bare 14-pin panel) | Robocraze OLED ₹156–169 (was sold out), robu.in, Amazon.in |
| 1 | week 1 | 2× Pro Micro nRF52840 (nice!nano v2 compatible) + male headers | Probots ₹699, Industrybuying ₹889+GST, robu ₹967 (often OOS). Avoid ₹7,800 Amazon.in listing |
| 2 | week 1–2 | LEOBOG Reaper 100-pack | computechstore.in ₹2,171 |
| 2 | week 1–2 | temperature-controlled soldering iron (if only basic iron), flux, 0.5–0.6 mm solder, multimeter, tweezers | local / Amazon.in |
| 3 | after paper + breadboard pass | Corne v3 PCBs ×5 from JLCPCB (~$2–5 + ₹250–700 ship; small orders usually duty-free but not guaranteed) | jlcpcb.com |
| 3 | with PCB | 50× Kailh MX hot-swap sockets (CPG151101S11), 50× 1N4148W SOD-123 | LCSC (ships with JLC order), meckeys.com |
| 4 | when PCBs arrive | machine-pin sockets/low-profile headers for controllers, OLED headers; option A: M2×15 standoffs, M2×5 + M2×6 screws, ≥ 3 mm feet, foam tape; option B: M2 heat-set inserts + M2×12 screws, PORON/silicone gasket strips, 10 mm feet | robu, Amazon.in |
| 4 | when PCBs arrive | blank DSA PBT caps (1u + 2×1.5u) | meckeys.com (₹40–150 per modifier) |
| 5 | last (ordered when PCBs ship) | 2× protected 603048 LiPo (~900 mAh), 2× slide switch; option A: clear 3 mm acrylic bottom plates + 2 mm OLED covers (local laser shop), FR4 switch plate added to the JLCPCB order; option B: OLED window, optional PC plate | robu/Robocraze/Amazon.in, laser shop |

## Directory contract (who writes what)
- `docs/SPEC.md` — orchestrator only.
- `docs/handoff/<agent>.md` — each agent writes ONE handoff file when done: what you produced (paths), key numbers other agents need, what is verified vs unverified, open issues. Read other agents' handoffs if they exist.
- `cad/` — CAD agent. Must produce `cad/out/geometry.json` (contract below) EARLY, before finishing the rest, so others can use it.
- `firmware/` — firmware agent (`firmware/zmk-config/`, `firmware/arduino/`, `firmware/animations/`).
- `breadboard/` and `bom/` — electronics agent (wiring diagrams SVG, BOM CSV, wiring of battery/switch).
- `render/` — render agent (interactive 3D demo + static renders).
- `guide/` — guide writer (final `guide/index.html` + assets it embeds, copied into `guide/assets/`).
- `review/` — reviewer.

### geometry.json contract (units mm, origin = left-half PCB top-left, x right, y DOWN toward the user, angles degrees clockwise-positive)
```json
{
  "source": "crkbd v3 kicad | fallback",
  "pcb_outline_left": [[x,y], ...],
  "case_outline_left": [[x,y], ...],
  "keys_left": [{"id":"L_R0C0","row":0,"col":0,"x":0,"y":0,"rot":0,"w":1.0,"label":"TAB"}, ...],
  "controller_left": {"x":0,"y":0,"rot":0,"w":18,"h":33,"usb_edge":"top"},
  "oled_left": {"x":0,"y":0,"w":38,"h":12,"active_w":22.4,"active_h":5.6},
  "battery_pocket_left": {"x":0,"y":0,"w":0,"h":0,"depth":0},
  "power_switch_left": {"x":0,"y":0},
  "z_stack": {"floor":0,"pcb_bottom":0,"pcb_top":0,"plate_bottom":0,"plate_top":0,"case_top":0},
  "right_half": "mirror of left across x = <value>; list any non-mirrored parts",
  "screws_left": [{"x":0,"y":0}]
}
```

## Quality bar
- Every file you claim exists must exist; every number must be computed or sourced. Mark anything not physically verified as such.
- Beginner tone: second person, short sentences, define jargon, "what you should see" checks.
- No tool output may claim compilation/flash/printing success unless you actually did it.
- Keep secrets/personal info out of all files.
- macOS environment: python3 is 3.14 (cadquery may not have wheels — use `uv` with python 3.12, or `brew`, or a pure-python/manifold3d/trimesh approach). Node is v10 (old) — avoid npm builds; vendor libraries as plain files downloaded with curl if needed. Google Chrome exists at `/Applications/Google Chrome.app` for headless screenshots. Use a venv inside your own folder, never pollute the root.
