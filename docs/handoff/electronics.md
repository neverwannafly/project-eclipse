# Handoff: electronics / breadboard / BOM agent

## Files produced

**Diagrams** (SVG in `breadboard/diagrams/`, PNG renders in `breadboard/diagrams/png/`):

| No. | File | Shows |
|---|---|---|
| 01 | `01-one-key-uno.svg` | One key on D2 with INPUT_PULLUP. The button sits across the gap, in holes 12e/14e/12f/14f. Wire D2 → 12b and GND → 14i (diagonal legs). |
| 02 | `02-matrix-3x3-diodes.svg` | 3×3 matrix on a **full 830-point (63-column)** board. Rows D2/D3/D4 → 11f/29f/47f. Cols D5/D6/D7 → 6d/12d/18d. Diodes sit in row g with the band toward the row strip. |
| 03 | `03-ghosting-no-diodes.svg` | Same wiring with plain wires where the diodes were. Hold R1C1 + R1C2 + R2C1 and R2C2 shows as a ghost. |
| 04 | `04-oled-uno.svg` | OLED in 14f–17f (GND VCC SCL SDA). GND → 14j, 5V → 15j, A5 → 16i, A4 → 17h. Address 0x3C. |
| 05 | `05-nrf52840-macropad-oled.svg` | nRF52840 2×3 macropad plus OLED on F-M jumpers. **Uses exactly the firmware `eclipse_bb` pins** (below). |
| 06 | `06-battery-switch-nrf52840.svg` | Battery → switch → B+, and B− → GND. Includes the multimeter polarity check, finding which switch position is ON, and the after-soldering check. |
| 07 | `07-corne-v3-what-goes-where.svg` | Corne v3 top and bottom views. Diodes and sockets are on the bottom. The controller sits on top, face-down. Also shows the OLED header, reset, and the battery/switch route. |
| 08 | `08-diode-matrix-schematic.svg` | Diode as a valve, the scanning 3×3, and the sneak path. |
| 09 | `09-soldering-sod123-hotswap.svg` | SOD-123 diode (tin one pad, tack, solder the other pad, reflow the first) and the hot-swap socket. |
| 10 | `10-multimeter-basics.svg` | Continuity, diode mode, DC volts. |

**Generator scripts** are in `breadboard/src/`: `make_diagrams.py`, `diagrams_more.py`, `parts.py`, `svglib.py` and `render_png.py`. They need Python 3 with the standard library only. Corne geometry is in `src/data/corne_v3_left.json`, extracted from the v3-final KiCad file.
- To regenerate the SVGs, run `python3 make_diagrams.py [NN …]`.
- To render the PNGs, run `python3 render_png.py [NN …]`. It uses headless Chrome.

**Other files:**
- `breadboard/PINOUT.md`: nice!nano v2 / clone pin table, power (RAW/BAT/VCC/P0.13), clone caveats, the Corne battery mod, and the OLED header order. Sources S1–S11, each with its HTTP status.
- `bom/bom.csv`: 32 lines. Columns: stage, qty needed and to buy, the spec to check, search terms, shop, ₹, and O/E (observed or estimate).
- `bom/ORDER-PLAN.md`: stages 0–5, the JLCPCB step-by-step, tools to buy or borrow, budget, and link checks.
- `bom/sourcing.md` belongs to the sourcing agent. I did not modify it; I reused its prices.

## Pin plans (final; both match the firmware sketches and overlay)

**Uno lab** (sketches 01–04)
- Rows D2, D3, D4 are driven LOW one at a time. Rows that aren't being scanned are set to **INPUT (high-Z)**, never OUTPUT HIGH.
- Cols D5, D6, D7 use INPUT_PULLUP.
- The one-key test uses D2.
- OLED: SDA = A4, SCL = A5, VCC = 5V, GND. Use 3.3 V instead if the module says so.
- Labels are **1-based** (R1C1…), the same as the sketches print.

**nRF52840 breadboard macropad** (ZMK `eclipse_bb`, col2row)

| Pro Micro pin | nRF pin | Role |
|---|---|---|
| 21 | P0.31 | col 0 |
| 20 | P0.29 | col 1 |
| 19 | P0.02 | col 2 |
| 4 | P0.22 | row 0 |
| 5 | P0.24 | row 1 |
| 2 | P0.17 | OLED SDA |
| 3 | P0.20 | OLED SCL |
| VCC (3.3 V, switched by P0.13) | | OLED VCC |
| GND | | OLED GND |

- These are the same pins as Corne left rows 0–1, cols 0–2.
- Keys 1–6 type a, b, c, Enter, FN, Backspace.
- The brief's earlier plan (cols 6/7/8) was **superseded**. All files now say 21/20/19.

**Corne v3** (from the KiCad file, verified)
- Rows are Pro Micro 4, 5, 6, 7.
- Left cols are 21, 20, 19, 18, 15, 14. The right half reverses them.
- Each diode's pad 1 (cathode) is on a row net.
- Diodes are SOD-123 and, together with the hot-swap sockets, go on the **bottom**.
- The controller goes on the top, **face-down** (components toward the PCB), with USB toward the top edge, the same on both halves.
- The OLED header J2/J4 order, left to right in the front view, is **SDA, SCL, VCC, GND**.
- The inner thumb keys SW21/SW42 are 1.5u.

**Diode rule for every stage:** anode on the column/switch side, band (cathode) toward the ROW.

## Things other agents must align with

- **Guide agent: OLED pin order.** Common 0.91″ modules are labelled GND VCC SCL SDA, but the Corne header is SDA SCL VCC GND. Tell the reader to match by the printed labels and never by position. See PINOUT.md.
- **Guide and CAD agents: the battery wiring mod.**
  1. Battery + goes through the inline slide switch to the controller's **B+ pad**.
  2. Battery − goes to **B−**.
  3. **On the Corne v3, RAW (U1 pad 24) has no trace to anything else on the PCB.** It sits on its own net, `Net-(U1-Pad24)`. The PCB has no battery pads.
     - A wire soldered to that RAW hole reaches the battery input only through the socket pin into the controller's RAW pin.
     - That is option B in diagram 06/PINOUT, allowed only after a B+↔RAW continuity check on your clone.
     - Option A, soldering directly to B+, is preferred.
  4. With the switch inline, the battery **charges only while the switch is ON**. Tell the reader.
- **Guide and BOM: controllers and sockets.**
  - The keyboard controllers need **round** male pins to fit the machine-pin sockets. The breadboard board uses square pins.
  - Recommendation: buy **3 controllers**.
  - The reader must measure the PCB-to-controller-underside gap. It must be ≥ 3.4 mm, because the USB-C hangs underneath.
  - Then pick the matching CAD set: about 4 mm uses the main files, about 8.5 mm uses `cad/out/variant-std-headers`.
- **Orchestrator: JLCPCB.**
  - The SPEC's "$2–5" is wrong. The panel is 275.5 × 105.6 mm. Expect about $12–25 for 5 panels plus about $9–25 shipping (estimate).
  - Use tag **v3-final** and release asset `corne-cherry-v3.0.1/corne-cherry-gerber.zip`. **Never use `main`**, which is v4 RP2040.
- **Screws** are M2 × 12 socket- or pan-head (not M2 × 6/8 countersunk), 20 total, into 20 OD 3.2 mm inserts. The BOM is already updated.
- **Diodes:** buy 100 × 1N4148W **SOD-123** (the SPEC said 50). The extras cost almost nothing.
- **Breadboard size:** diagrams 02, 03 and 05 need a full 830-point board. A half-size board is too short.
- **Numbering:** the Uno sketches print 1-based names (R1C1). ZMK and KiCad are 0-based (row0/col0). Diagram 05 uses R0C0 labels, the same as ZMK. Diagram 08 explains the difference.
- **TRRS is not fitted** (wireless split). The diagrams show it as unused.

## Verified vs unverified

**Verified from primary files or docs:**
- The Corne v3 nets, pads, diode orientation, OLED order and RAW-not-connected come from the KiCad file at tag v3-final.
- The gerber zip is HTTP 200; its SHA is recorded in ORDER-PLAN.md, and its outline measures 275.5 × 105.6 mm.
- The nice!nano v2 pinout and power facts come from the nicekeyboards docs and pinout image, the ZMK board files, and Zephyr.
- The clone caveats come from the joric wiki.
- The LCSC part status was checked directly.
- I checked every wire in diagrams 01–05 against the sketch and overlay pin numbers, and looked at every PNG.

**Unverified:**
- **No circuit was built or measured by me.**
- Clone boards vary: the battery pad labels (B+/B− vs BAT±), the charge current (about 100 mA, or about 300 mA with a boost jumper on some clones), the LED colours and the bootloader version. Check them on arrival; PINOUT.md has the first-day checklist.
- On the nice!nano, P0.13 HIGH = VCC on. ZMK and the pinout image agree on this, but the docs text says otherwise.
- The pin order on any OLED you buy may differ from the drawings.
- The JLCPCB price for this panel size was not quoted.
- The panel or "multiple design" fee is possible but not confirmed.
- The customs amount is an estimate.
- Amazon.in listings and prices are unverified: curl gets a bot wall. Robu and Robocraze prices came from search pages and the sourcing agent.
- The ₹ estimates are marked E in `bom.csv`.

## Open issues

1. Choose between 3 controllers or moving the pins over, and between low-profile and standard sockets. This decides the CAD variant.
2. A protected ≤ 5 mm LiPo with a JST-PH plug is scarce. The fallback is the Probots 502030/503040 cell with bare leads plus a PH 2.0 pigtail. Check polarity with the meter every time.
3. The 1.5u black DSA caps are out of stock at Meckeys. Try the YMDK ergo set on Amazon, or put a 1u cap in the 1.5u position.
