# Technical review: `guide/index.html` (Eclipse 42 Rev B)

Reviewer: hardware/firmware technical audit, 2026-12-14. Nothing outside `review/` was edited.
Scope: every number, wiring path, firmware step, CAD assumption, safety step and link in `guide/index.html`, checked against the source files. "Guide L123" means line 123 of `guide/index.html`.

**Summary:** 2 × P0, 11 × P1, 14 × P2.

The guide is mostly accurate:
- Pins, nets, diode direction, keymap, Kconfig names, build targets, the gerber SHA and the CAD z-stack all match their sources.
- Both firmware test suites pass.
- All 53/53 CAD checks pass in both variants.

The serious problems fall in places the CAD and the guide never model:
- the height of the OLED header stack;
- the order in which the battery is first connected.

---

## P0: wrong, unsafe, or will fail

### P0-1. The OLED header height is never set or measured. In the main CAD set it collides with the tower.
**Where in the guide:**
- L948–950: the socket-height table in §7.1.
- L956: the z-stack aside.
- L812: the Stage 4 row "Female header 40×1 (OLED socket)".
- L1090: §8.4 step 2.
- L1136: §8.6 step 1.

**Evidence:**
- The CAD places the OLED by the controller height, not by any header part:
  - `cad/src/geometry.py:209`: `z['oled_bottom'] = z['ctrl_top'] + P.OLED_ABOVE_CTRL`, with 0.6 mm EST (`cad/src/params.py:41`).
  - `cad/src/assembly.py:110`: the OLED header is modelled as a block that simply fills the space from `pcb_top` to `oled_bottom`.
- So the main set needs the OLED module's underside **6.2 mm** above the PCB top (16.1 − 9.9, `cad/out/verify-report.json` z_stack). The std variant needs **10.7 mm** (20.6 − 9.9, `cad/out/variant-std-headers/verify-report.json`).
- The BOM socket is a standard 2.54 mm female berg strip (`bom/bom.csv:22`, `bom/ORDER-PLAN.md:60`, guide L812). That is about 8.5 mm tall, plus about 2.5 mm for the male header's plastic, so the module ends up about **11.0 mm** above the PCB:
  - **Main set:** the module's underside sits at z ≈ 20.9 and its glass top at ≈ 23.7. The tower roof underside is at 19.5 and the acrylic at 20.7–22.2. That is a **≈4 mm collision**, so the frame cannot close.
  - **Std variant:** the module's underside is at ≈ 20.9 against a CAD value of 20.6. The glass top is at 23.7 against a roof at 24.0, which leaves only 0.3 mm. It fits by luck, and only if nothing sticks up (see P1-2).
- The original Corne uses low-profile Mill-Max parts for both the controller and the OLED: socket 315-43-112-41-003000 and OLED header 350-10-164-00-006000 (`cad/vendor/crkbd-v3/corne-cherry/doc/v3/buildguide_en.md:38,40`).

**Exact fix:**
1. In §7.1 (L938–943), add a second measurement step: *"Push the OLED module, with its pins, into the 4-pin socket and measure from the PCB top to the module's underside."*
2. Add it as a column to the L944 table:
   - **Main set:** the controller gap is 3.4–5.5 mm, **and** the OLED underside must be 6.0–6.4 mm above the PCB. That needs a low-profile (Mill-Max 315-style) OLED socket, or the module's male header soldered directly into J2 with a 4 mm spacer.
   - **`variant-std-headers`:** the controller gap is 7.0–10.0 mm, **and** the OLED underside must be 10.5–11.0 mm above the PCB. A standard 8.5 mm female header plus a 2.5 mm male header does this.
   - If your OLED underside is not within ±0.3 mm of the value for your set, rebuild with `OLED_ABOVE_CTRL` changed in `cad/src/params.py`.
3. Also add an OLED-header line to the L956 z-stack aside.
4. Change Stage 4 L812 to say *"standard height: only for `variant-std-headers`. For the main set, buy a low-profile OLED socket."*

### P0-2. The battery can reach B+ reversed, or with the switch ON, before anything is checked
**Where in the guide:** L1158–1168, §8.7 steps 1–8.

**Evidence:**
- Step 1 (L1159) checks polarity on the battery's own leads. Step 3 (L1161) re-checks "through the plug" **only for bare-lead batteries**.
- A battery that already has a JST plug gets a separately bought mating pigtail (`bom/bom.csv:30`). The colours of that pigtail's wires have no fixed relation to the battery's polarity (`breadboard/PINOUT.md:148-150`). In steps 4–6 (L1162–1164) the reader solders the pigtail's red wire to COM and its black wire to B− by colour, with no measurement.
- Step 8 (L1166) plugs the battery in without saying which way the switch should be. With the switch ON and the polarity reversed, −3.7 V goes straight onto B+ and the charger. The "Reads −3.8 V: unplug now" box (L1170) only fires after the damage is done. The nice!nano and its clones have no reverse-polarity protection on B+.

**Exact fix:**
1. Insert a step before L1162: *"Plug the battery into the pigtail you will solder to the board. Measure at the far ends of that pigtail's wires. Red probe on the wire you will solder to the switch COM must read +3.7 to +4.2 V. Mark that wire. Unplug the battery and keep it unplugged until step 8."*
2. Change L1166 to: *"Slide the switch to OFF. With USB unplugged, plug the battery in. Black probe on a GND pin, red probe on the switch COM pin: it must read +3.7 to +4.2 V. Only then slide the switch ON and measure B+."*
3. In diagram 06 panel D, add "switch OFF when first plugging in".

---

## P1: inconsistent or misleading

### P1-1. The breadboard steps never tell the reader to place the chain jumpers
**Where in the guide:**
- L480–485 (§2.3).
- L657–660 (§3.4).

**Evidence:**
- Diagram 02 needs six chain jumpers:
  - columns 6→24→42, 12→30→48 and 18→36→54;
  - rows 11→17→23, 29→35→41 and 47→53→59.

  These come from the "Chains" box in `breadboard/diagrams/02-matrix-3x3-diodes.svg`.
- Diagram 05 needs five chain jumpers: "C0 20↔38, C1 26↔44, C2 32↔50 · R0 25→31→37, R1 43→49→55" (`05-nrf52840-macropad-oled.svg`).
- The guide's steps only say "wire the row pins and column pins using the table". The table says "one leg of R1C1, R2C1, R3C1", but nothing tells the reader to link the strips. A beginner gets one working key per wire and "a whole row never reacts".

**Exact fix:**
- After L485 add: *"Add the chain jumpers listed in the 'Chains' box of diagram 02: columns 6→24→42, 12→30→48, 18→36→54; rows 11→17→23, 29→35→41, 47→53→59."*
- After L660 add the same for diagram 05: *"C0 20↔38, C1 26↔44, C2 32↔50, R0 25→31→37, R1 43→49→55."*

### P1-2. The OLED male header goes in "long pins up", and the leftover pin stubs collide with the tower
**Where in the guide:** L1136, §8.6 step 1. L1095, the round pins on the controller.

**Evidence:**
- With the long side up, about 4.5–6 mm of pin sticks out above the module PCB. The CAD leaves only `OLED_AIR = 0.6` mm above the glass (`params.py:43`) and `OLED_ABOVE_CTRL = 0.6` mm between the controller top and the OLED (`params.py:41`).
- The round male pins soldered "from the top" (L1095), and the B+/B− wire joints on the controller's back, also stick up into that 0.6 mm gap.

**Exact fix:**
- L1136: *"Push the 4-pin male header into the OLED socket, **long pins down** into the socket, short pins up. After soldering the module, clip the pin stubs flush."*
- L1095: add *"Clip the pin tips flush with the controller, and keep the B+/B− solder joints low (under 1 mm). The OLED sits about 0.6 mm above the controller."*

### P1-3. The battery wires have no planned route through the case
**Where in the guide:** L1165.

**Evidence:**
- The PCB edge is only `PCB_CLEAR = 1.0` mm from the wall (`cad/src/params.py:15`).
- The B+/B− wires start on top of the controller (z ≈ 15.5–20) and must get down to the switch pocket (z 2.4–7.9, `geometry.json` `power_switch_left`) and the battery pocket under the PCB.
- 26–28 AWG silicone wire is about 0.9–1.2 mm across, so two wires pinch in that gap.
- The Corne's 7 unused M2 holes are free pass-throughs, for example (116.68, 54.49) and (131.11, 63.01) near the controller (`geometry.json` `pcb_mount_holes_left`, noted there as "NOT used").

**Exact fix:** Add to L1165:

> Route the red and black wires down through the unused Corne M2 hole next to the controller (diagram 07), not around the PCB edge. Lengths: B+ to switch about 6 cm, battery leads about 10 cm.

### P1-4. The Stage 2 and Stage 3 budgets are under-added, and Ch 6 contradicts Ch 5
**Where in the guide:**
- L332, L333: journey cards.
- L792: Stage 2 subtotal.
- L799: Stage 3 PCB row.
- L803: Stage 3 subtotal.
- L843–850: budget table.
- L872: Ch 6 cost.

**Stage 2:**
- The guide's own Stage 2 rows add up to ₹5,673–6,068: 2,171 + 2,154–2,499 + 169 + 269 + 545 + 147 + 29 + 89 + 100–150.
- The guide states ₹5,300–5,900. `bom/sourcing.md:275` has 5,889.

**Stage 3:**
- The guide adds 1,750–2,300 (PCB), 380, 100 and 500–1,500 (customs), which gives ₹2,730–4,280. The guide states ₹2,250–3,500.
- The PCB figure 1,750–2,300 is based on the **135 × 95 mm** quote (`bom/bom.csv:17`: "$10.20 + $9.11 UPS"). The real panel is 2.3× that area.
- L872 and `bom/ORDER-PLAN.md:133` say "$20–35 ≈ ₹1,750–3,000 **including clearance**". But $20–35 × ₹88 is already ₹1,760–3,080 *before* clearance. This contradicts L799 ("+ customs") and L909 (₹500–1,500 extra).

**Exact fix:**
- Stage 2: ≈ ₹5,700–6,100.
- Stage 3 PCB row: ≈ ₹1,850–3,100 E (boards $12–25 + UPS $9.11, before customs).
- Stage 3 subtotal: ≈ ₹2,800–5,100.
- Ch 6 L872: "≈ $21–34 ≈ ₹1,850–3,000, **plus** ₹500–1,500 clearance".
- Total: ≈ ₹13,300–19,500. Say plainly that the realistic total is over the ₹15,000 ceiling unless the reader borrows tools.

### P1-5. The socket-height table gives point values, an unsupported "most likely", and no tolerance bands
**Where in the guide:** L947–950, and L810 ("Standard height (about 8.5 mm controller gap)").

**Evidence:**
- **Tolerance:** the USB slot tolerates ±1.5 mm (`verify-report.json`: "plug still clears for dz in [-1.5, 1.5]"). But the tower only has 0.6 mm of air (`params.py:41,43`) if the OLED follows the controller.
- **"Most likely for you":** this is unverified. `bom/sourcing.md:115` only *assumes* the Zbotic round-hole strip is standard height. The Corne guide lists a cheap "2.54 1row female sliv" round strip as the *alternative to the low-profile* Mill-Max socket (`buildguide_en.md:38`), and that type is usually about 3–4.5 mm tall. Also, `ECLIPSE_CTRL_SOCKET_H` (`params.py:38`) is measured from the PCB top to the controller underside, so it includes any plastic collar on the male pins.

**Exact fix:**
1. Replace "about 4 mm" and "about 8.5 mm" with ranges: "3.4–5.5 mm → main set" and "7.0–10.0 mm → `variant-std-headers`".
2. Delete "Most likely for you" and say "measure; don't guess".
3. Add the OLED-height condition from P0-1.

### P1-6. The wrong hex key size for M2 socket-head screws
**Where in the guide:** L1510, "2 mm hex key or screwdriver".

**Evidence:** M2 socket-head cap screws (ISO 4762) take a **1.5 mm** hex key. M2 button-head screws take 1.3 mm. The guide's own spec is "socket or pan head" (L814, `cad/out/PRINT-CARD.md:47`).

**Exact fix:** "1.5 mm hex key (socket head) or a #1 Phillips (pan head)".

### P1-7. Soldering the pigtail to a live bare-lead cell needs explicit short-circuit steps
**Where in the guide:** L1161. This is also in tension with L1035: "Never solder anything while USB or a battery is connected".

**Evidence:**
- The recommended cells are Probots 502030 and 503040, both "open-ended" (`bom/bom.csv:29`, `bom/sourcing.md:145`). So the reader *must* solder onto a live cell.
- The only instruction is "one wire at a time".

**Exact fix:** Replace L1161 with:

> 1. Tape the black lead's bare end over with electrical tape.
> 2. Slide heat-shrink onto the red lead **before** soldering.
> 3. Solder red to red, shrink it, and only then untape black and repeat.
> 4. Never cut or strip both leads at once: cutter jaws across both wires short the cell.
> 5. Keep the iron tip away from the pouch.
>
> This is the one exception to the "no battery connected" rule.

### P1-8. Common OLED modules will probably not line up with J2. Tell the reader up front.
**Where in the guide:** L1134, L1138–1139.

**Evidence:**
- `corne-cherry.kicad_pcb:259-293` (J2) and `:1574-1616` (J4) both have pads 1–4 = SDA, SCL, VCC, GND from left to right, with no rotation, so both halves are the same. That matches the guide.
- The common module (Robocraze lists "GND, VCC, SCL, SDA", `bom/sourcing.md:40`) lies screen-up over the controller with its header at the user end (`geometry.json` `oled_left.note`). If its labels run in the usual order, the result is mirrored against J2: GND lands on SDA, and VCC on SCL. This is a geometric deduction and is not verified on a module. `bom/bom.csv:6` already says "opposite of Corne header: you will wire/flip".
- The guide's fallback is "four short wires". That is safe, but it changes the OLED height (P0-1) and is not described.

**Exact fix:** Add to L1139:

> Many GND-VCC-SCL-SDA modules come out exactly mirrored on the Corne. Buy a module listed as 'for Corne / crkbd' (SDA SCL VCC GND), or use four short wires. If you use wires, glue the module at the same height as the socket would hold it (see §7.1).

Also mention J4 for the right half.

### P1-9. The CAD rebuild route ("anything else") is not runnable as described
**Where in the guide:** L950.

**Evidence:**
- `cad/README.md:54-57` needs `ECLIPSE_CTRL_SOCKET_H=… ECLIPSE_OUT=… .venv/bin/python src/build.py`, run inside `cad/` with its cadquery venv (Python 3.12 via uv; `docs/SPEC.md:93`).
- The guide gives only the environment variable.

**Exact fix:** Quote the README command in full. Add: "needs the CAD Python environment, see `cad/README.md`. If that's too much, ask for a rebuild."

### P1-10. Only the left half's OLED header is named
**Where in the guide:** L1134, L1090.

**Evidence:** The right half's header is J4 (`corne-cherry.kicad_pcb:1574-1616`, nets SDA_r/SCL_r/VDD/GNDA). It has the same order.

**Exact fix:** "J2 (left) / J4 (right), both SDA, SCL, VCC, GND from left to right".

### P1-11. Deep-sleep and idle claims do not hold while USB is plugged in
**Where in the guide:** L1242.

**Evidence:** `firmware/vendor/zmk-v0.3/app/src/activity.c:78`: `if (inactive_time > MAX_SLEEP_MS && !is_usb_power_present())`. ZMK never deep-sleeps while it is on USB power.

**Exact fix:** "After 30 minutes **on battery** the keyboard goes into deep sleep (not while USB is plugged in)."

---

## P2: nits

1. **Cover spec, L318:** "17.9 mm tall" is the rim height only. → "17.9 mm at the rim, 22.2 mm at the OLED tower (26.7 mm for the std-header variant)". Source: `geometry.json` `case_size_left` [148.75, 106.9, 22.2].
2. **L1051:** "the 54 small LED footprints" is the count for the whole panel. The KiCad file has 54 `LED*` references across both halves, so it is **27 per half** (21 backlight + 6 underglow, `buildguide_en.md:36-37`).
3. **L902, JLC "Remove order number":** the description is backwards. "Specify a location" is free but needs a `JLCJLCJLCJLC` silkscreen marker, which the original gerbers don't have. "Remove" is the paid option. Keeping the default is correct, but fix the sentence. Same issue at `bom/ORDER-PLAN.md:118`.
4. **L894–895, JLC panel options:** two distinct halves in one breakaway frame may be classed "Panel by Customer" with "Different design: 2". The guide flags the risk (L908). Add: "if the reviewer asks, accept 'Panel by Customer'".
5. **L857:** "Skip the breadboard and jumpers: saves ₹124". 124 = breadboard (69) + the M-M set (55) only (`bom/bom.csv:5`). The M-F set is still needed. → "Skip the breadboard and M-M jumpers".
6. **L767, Robu R175175:** it is listed as a nice!nano-compatible option, but the listing does not mention nice!nano or charging (`bom/sourcing.md:22`). → Add "(listing doesn't promise charging; check)".
7. **L634, L1476:** run from a standalone clone, `check_keymap.py` only checks binding counts. Key names are checked only if `../vendor/zmk-v0.3` exists (`scripts/check_keymap.py:173-177`). A typo like `&kp ESCC` passes there. → "inside the kit folder it also checks key names; elsewhere it only counts".
8. **L662, macOS flashing:** add the Finder-error fallback: `cp -X ~/Downloads/firmware/eclipse_breadboard.uf2 /Volumes/NICENANO/`. Some macOS versions refuse UF2 copies in Finder.
9. **L615:** `brew install gh` assumes Homebrew is installed (`docs/handoff/guide.md:78`). Add "(install Homebrew from brew.sh first, or use GitHub Desktop)".
10. **L1053, reset switch:** once the case is closed, the 2.2 mm paperclip hole only works if RSW1 is fitted. A keymap mistake that breaks ADJ then means opening the case. → "Strongly recommended: fit it."
11. **L1153:** the guide recommends a 600 mAh 503040 (L828), but the nice!nano docs pair the ~100 mA default with 100–500 mAh cells (`PINOUT.md:75-78`). A 600 mAh cell is safe, just slow to charge. Say so. Also: "if your clone's listing states a charge current over 250 mA, don't use the 250 mAh 502030".
12. **L828 / L755, cell size:** a "503040" with its protection board and tape can measure over 5.0 × 30 × 44. The CAD leaves only 0.3 mm of air over the battery (`verify-report.json`: "air above battery 0.30 mm"). → "Measure the real cell; prefer ≤ 4.7 mm thick. Put a layer of Kapton or electrical tape on top."
13. **L587, L1575, double-tap reset:** shorting RST to GND with tweezers is right next to RAW and VCC (`PINOUT.md:35-38`). → "Never tweezer-tap with a battery connected; use the reset button or the ADJ Boot key."
14. **Bot-walled links:**
    - 13 Robocraze links return **429**, Cloudflare "retry-after: 60".
    - 6 links return **403**, Cloudflare `cf-mitigated: challenge`: 5 Robu and 1 Zbotic.
    - These are known shops and are **bot-blocked, likely fine**.
    - The 5 Amazon.in links return 200, but the page may be a bot wall. The product content was not verified.

Other small things:
- Diagram 05 step 3 says "Unplug USB, add the battery", while guide L676/L688 says keep USB and use OUT_TOG. Align the diagram text.
- Ch 10 experiment 1 (L1549): the 3 mm bottom foam also needs holes for the 10 screw bosses (`SCREW_BOSS_D = 9.5`, `params.py:60`).

---

## Verified correct (no action)

**Matrix pins:**
- Rows 4/5/6/7, left columns 21/20/19/18/15/14, right columns reversed, `col2row`: `firmware/vendor/zmk-v0.3/app/boards/shields/corne/corne.dtsi:59-69` and the `corne_left` / `corne_right` overlays.
- This matches KiCad: pad 7 = row0 = pin 4, and pad 20 = col0 = pin 21 (`corne-cherry.kicad_pcb:3141+`).
- Guide L1107–1108 and L1629 agree.

**Diode orientation:**
- All 42 `kbd:D3_SMD_v2` footprints are on B.Cu, with pad 1 (K) on a row net.
- This matches `diode-direction = "col2row"` and the guide's "stripe toward the row" (L386, L1063).

**Controller orientation:**
- U1 and U2 are both `ProMicro_v3` on F.Cu with the same rotation. Pad 1 (TX) is at +x and pad 24 (RAW) at −x, which is face-down, USB to the rear, on **both** halves (`corne-cherry.kicad_pcb:3141,3344`).
- The build guide says "with components facing PCB" (`buildguide_en.md:178`).
- RAW (pad 24) is on a single-pad net, `Net-(U1-Pad24)` and `Net-(U2-Pad24)`, so it is unconnected, as the guide says at L1157.
- Guide L1050, L1093 and diagram 07 are correct.

**Breadboard pad:**
- `eclipse_bb.overlay:62-70` uses rows `&pro_micro 4/5`, columns 21/20/19, and I²C on `pro_micro_i2c` (2 = SDA, 3 = SCL).
- This matches guide L647–655 and diagram 05. I traced the SVG wire paths:
  - Pin 21 (column 7, x = 202) → hole 20c; pin 20 → 26c; pin 19 → 32c.
  - Pin 4 → 25j; pin 5 → 43j.
  - Pin 2 → OLED SDA; pin 3 → OLED SCL; VCC (top row) → OLED VCC; GND (bottom row) → OLED GND.
- Board orientation: USB left, component side up, top row RAW GND RST VCC 21…, bottom row 1 0 GND GND 2 3 4 5. This is correct for a face-up Pro Micro rotated 90°.

**Arduino sketches vs guide and diagrams 01/02/04:**
- Pins: D2 for the key; rows {2, 3, 4}; columns {5, 6, 7} with INPUT_PULLUP; unscanned rows set to INPUT.
- Timing: debounce 10 ms for one key and 8 ms for the matrix. 115200 baud.
- OLED: 0x3C, `setRotation(3)`, FRAME_MS 125 (8 fps).
- Serial strings match L452–457, L491–495 and L555–557.
- Diagram 04 holes: GND 14j, 5V 15j, A5 16i, A4 17h. These match L532–539.

**Keymap:**
- The guide's rendered diagram matches `config/corne.keymap` binding-for-binding in all 4 layers × 42 keys. I compared every `title=` attribute in the KEYMAP block in order.
- These all match: the exercise answers (L1462–1469), the quiz (L1483–1486), Studio on the B position, Boot at the far corners, and Lock = `LC(LG(Q))`.

**Firmware config:**
- Kconfig symbols `CONFIG_ECLIPSE_OLED_FLIP` and `_INVERT` exist (`firmware/zmk-config/Kconfig:37-41`).
- `BT_CTLR_TX_PWR_PLUS_4` is set in `corne.conf:26`.
- Pinning: `west.yml` has `revision: v0.3`; `build.yml` uses `build-user-config.yml@v0.3`; the vendored ZMK is at tag v0.3, `edf5c08`.
- `build.yaml` has 4 targets with the stated artifact names, `nice_nano_v2`, and a commented `nice_nano//zmk` block.
- Actions output: the merged artifact name is `firmware` (`build-user-config.yml:172-178`) and the build step is "West Build".
- Keyboard names: "Corne" comes from the shield `Kconfig.defconfig:3-4`; "Eclipse BB" comes from the `eclipse_bb` defconfig.
- OLED blanking: `ZMK_DISPLAY_BLANK_ON_IDLE` defaults to y for SSD1306 (`app/src/display/Kconfig:12-14`).

**Prebuilt files:** the `SHA256SUMS` all match. All 4 UF2 files have family 0xADA52840 and base address 0x26000, which is right for the nice!nano S140 6.1.1 layout.

**Gerber:** I re-downloaded it. The SHA-256 is `4290c287…630696e`, which matches guide L878. The release assets are corne-cherry-gerber, plates-top, plates-bottom and plates, as L877 says.

**CAD z-stack** (`verify-report.json`): the plate top (14.9) is 5.0 mm above the PCB top (9.9).

USB slot:
- Main set: centre at 12.27, from 13.9 − 3.26/2 (`USBC_H = 3.26`).
- Std variant: centre at 16.77.
- Slot is 14 × 10; a 12 × 7 plug clears it by 1.0 mm at the sides and 1.5 mm above and below.

Battery:
- Pocket floor at 1.2, plus a 5.0 mm battery, puts the battery top at 6.2. The socket bottoms are at 6.5.
- Rated maximum 34 × 44 × 5.0. The 402030, 502030 and 503040 all fit by dimensions.

Inserts and screws:
- Insert hole 3.0 mm for OD 3.2 inserts, 4.5 mm deep.
- M2 × 12: head seat at 3.5, tip at 15.5, split at 12.4, so engagement is 3.1 mm. The insert hole top is at 16.9, so a 14 mm screw (tip at 17.5) bottoms out.

**Print settings:** these are sane for PETG and PLA: 0.2 mm layers, 4 walls, 5/5 top/bottom layers, 25–40 % gyroid, a 5 mm brim, bridge advice for the ~20 mm tower roof. The insert temperatures (220–230 °C PETG, 200–210 °C PLA) are at the cool end, which is safe.

**Paper templates:** `fit-L.svg` is 297 × 210 mm with a 50 mm bar.

**Guide assets:** every file in `guide/assets/` is byte-identical to its source.

---

## Checks run

| # | Check | How | Result |
|---|---|---|---|
| 1 | Read SPEC + 6 handoffs | `docs/SPEC.md`, `docs/handoff/*.md` | done |
| 2 | Guide numbers vs `geometry.json` / `params.py` / PRINT-CARD | Manual cross-check of every dimension, height, screw, insert, gasket, foot, slot and battery figure | **PASS**, except the cover height nit (P2-1) |
| 3 | Guide prices and quantities vs `bom.csv` / ORDER-PLAN / `sourcing.md` | Line items match; recomputed the subtotals | **FAIL**: Stage 2 and Stage 3 subtotals and the Ch 6 contradiction (P1-4) |
| 4 | Arduino pin defines vs guide vs diagrams 01/02/04 | grep of `.ino` files + SVG text and hole tables | **PASS** |
| 5 | Breadboard chain jumpers called out in steps | Diagram "Chains" boxes vs guide steps | **FAIL** (P1-1) |
| 6 | `eclipse_bb` overlay vs diagram 05 | Overlay lines 62-70 vs SVG wire paths traced by coordinates | **PASS** |
| 7 | Diode orientation vs `diode-direction` | KiCad pad 1 nets for all 42 diodes; corne.dtsi line 63 | **PASS** |
| 8 | OLED header order (J2/J4) | KiCad pads | **PASS** (the guide's order is right); the module mismatch is flagged (P1-8) |
| 9 | Controller orientation, left and right | KiCad U1/U2 layer, rotation, pad positions; Corne build guide line 178 | **PASS** |
| 10 | Battery → switch → B+, and charging only when ON | PINOUT.md, diagram 06, guide | Wiring **PASS**; first-connection sequence **FAIL** (P0-2) |
| 11 | OLED stack height vs case | `geometry.py:209`, `assembly.py:110`, BOM header | **FAIL** (P0-1, P1-2) |
| 12 | Keymap vs rendered cheat sheet + exercises | Every `title=` in the KEYMAP block compared in order with the parsed `corne.keymap` | **PASS**, 168/168 bindings |
| 13 | `build.yaml` / `west.yml` / workflow pin | File read + vendored v0.3 workflow | **PASS** |
| 14 | Kconfig names used in the guide | `zmk-config/Kconfig` | **PASS** |
| 15 | Flash / settings_reset / pair steps for v0.3 on macOS | ZMK v0.3 source + guide | **PASS**, with nits P1-11, P2-8 |
| 16 | `sh firmware/tests/run_tests.sh` | Ran it | **PASS**: ALL TESTS PASSED (headers current, 42×4 + 6×2 bindings, 50/50 compositor frames bit-identical, 5/5 sketches type-check) |
| 17 | `python3 firmware/zmk-config/scripts/check_keymap.py` | Ran it in place, and in a standalone copy | **PASS**: ALL GOOD (standalone skips key-name checks, P2-7) |
| 18 | Prebuilt UF2 integrity | `shasum -c`, UF2 header parse | **PASS** |
| 19 | `verify-report.json`, main + std variant | Parsed | **PASS**: 53/53 each |
| 20 | z-stack sanity (5.0 mm plate, USB slot, battery, inserts, screws) | Recomputed | **PASS** |
| 21 | STL exists and is non-empty for every part the guide names | `ls -la` | **PASS**: tray, frame, plate, oled-cover L/R, coupon, tent-foot (10 KB–2.5 MB); variant tray, frame, cover L/R present |
| 22 | Print settings sane for PETG/PLA | PRINT-CARD | **PASS** |
| 23 | Gerber SHA + release assets | curl + GitHub API | **PASS** |
| 24 | Local href/src in the guide | `test -s` on all 34 local paths + all `#anchors` | **PASS**: 0 missing, 0 broken anchors |
| 25 | Guide assets identical to sources | `cmp` | **PASS** |
| 26 | External links (57 unique) | `curl -L --max-time 15` | 38 × 200; 13 × 429 (Robocraze) and 6 × 403 (Robu, Zbotic), all Cloudflare bot blocks, **likely fine**; 0 dead links |
| 27 | Safety (LiPo, polarity, charge current, insert temperatures, fumes, 5 V / 3.3 V, shorting) | Manual | **FAIL** on P0-2 and P1-7; the rest pass (fume, lead, insert and protected-cell rules are present; no 5 V reaches a 3.3 V pin; TRRS warning is present) |
