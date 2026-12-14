# Project Eclipse 42 Rev B: staged order plan (India)

Prices were checked on **2026-12-14**.
- **O** means observed: someone actually saw the price on the listing (this agent or the sourcing agent, see `bom/sourcing.md`).
- **E** means estimate: nobody saw this price.

Prices and stock change every week, so check the listing before you pay.
- Every line, with search terms and the spec to check, is in `bom/bom.csv`.
- Full listing tables with URLs are in `bom/sourcing.md`.

Rule: **don't buy a stage until the stage before it works**, except that Stages 4 and 5 are ordered the day JLCPCB ships the PCBs, so they arrive together. Stage 1 parts cost about ₹2,800 and prove the whole toolchain. End to end, plan on about 5–8 weeks.

*Rev C (battery): with RGB a 4 mm cell lasts only 5–11 h, so the battery is now a **6 mm 603048 (~900 mAh)** per half. There are two case options: **A, the naked/sandwich build** (FR4 switch plate, M2 × 15 standoffs, clear acrylic bottom; recommended first; files in `cad/out/sandwich/`) and **B, the Rev C printed case** (`cad/out/standard-headers/` or `cad/out/lowprofile/`). Rows marked *(Rev C only)* or *(option A)* are needed for one option only.*

*Rev B.2: RGB lights are now part of the main build (Stage 3 LED rows, budget updated).*

*Rev B.1 (after review): flux, solder and tweezers moved to Stage 1; calipers, reset buttons, hex key and Kapton added; batteries were 4 mm cells (replaced in Rev C); case files live in `cad/out/standard-headers/` (default) or `cad/out/lowprofile/`. Budget recomputed from the rows. Guide: `guide/index.html`, Chapter 5.*

---

## Stage 0: now (₹0)
Print the paper template. A friend prints the test coupon. Buy nothing yet.

## Stage 1: order today, breadboard (≈ ₹2,800; ≈ ₹3,500 with a 3rd controller)

| Qty | Item | Type this in the search box | Check on the listing | ₹ |
|---|---|---|---|---|
| 10 | 6×6 tactile buttons | `tactile push button 6x6 4 pin` | 4 legs, through-hole | 16 O |
| 10–20 | 1N4148 diodes (through-hole) | `1N4148 diode` | It must say 1N4148, **not 1N4007** | 35 O |
| 1 | 830-point breadboard | `MB102 830 point breadboard` | **830 points (63 columns).** Diagrams 02, 03 and 05 use all 63 columns. | 69 O |
| 40+40 | M-M and M-F jumpers, 20 cm | `male to male jumper wires 20cm 40pcs`, `male to female jumper wires` | You need M-F to connect the OLED in diagram 05 | 104 O |
| 3 | 0.91″ OLED | `0.91 inch 128x32 I2C OLED SSD1306 4 pin` | **4-pin I²C module** (GND VCC SCL SDA) with the small regulator board. **Not** the bare 14-pin panel. It must say SSD1306 and 128×32. | 567 O (Robu ₹189 each) |
| 2 (+1) | Pro Micro nRF52840 | `Pro Micro nRF52840 nice!nano v2` | nRF52840, USB-C, "nice!nano v2 compatible", charging circuit. Avoid the ₹7,800 Amazon listing. | 699 each O (Probots) |
| 2 | 40-pin male header (square pins) | `40 pin male berg strip` | Only for the **breadboard** controller | 18 O |
| 1 | 0.6–0.8 mm flux-core solder | `solder wire 0.6mm 63/37` | 63/37 is easiest. Needed in Stage 1B for the header pins. | 269 O |
| 1 | Flux pen (951 / no-clean) | `951 flux pen` | Real flux, not an empty refill pen | 169 O |
| 1 | ESD fine tweezers | `ESD tweezers set` | Pointed tip | 147 O |

**Why a 3rd controller?**
- The keyboard controllers plug into **round machine-pin sockets**, so they need **round** male pins.
- The breadboard controller needs **square** male pins. Pushing square pins into machine-pin sockets ruins the sockets.
- So the cleanest plan is three boards: one stays on the breadboard, and two get round pins for the keyboard.
- Option with only two boards: use the breadboard board first, then desolder its square header and fit round pins. A beginner will find the desoldering hard.

## Stage 2: when Stage 1B works, switches and tools (≈ ₹5,400–5,900)

| Qty | Item | Search | Check | ₹ |
|---|---|---|---|---|
| 100 | LEOBOG Reaper linear switches | `LEOBOG Reaper switch 100` (computechstore.in) | 5-pin. 42 are used and the rest are spares. | 2,171 O |
| 1 | Iron (see the tools table below) | | | 2,154–2,499 |
| 1 each | Multimeter, wick, cutter, IPA | see the tools table | | ≈ 760–810 |
| 1 | Digital vernier caliper 0–150 mm | `digital vernier caliper 150mm` | 0.1 mm. Measures the X/Y heights (CAD B.1) and the battery | 300–400 E |

## Stage 3: after the paper test and the breadboard both pass

| Qty | Item | Search | Check | ₹ |
|---|---|---|---|---|
| 5 panels | Corne Cherry v3 PCB (JLCPCB) | see the step-by-step below | 2 layers, 1.6 mm | ≈ 1,850–3,000 E (boards $12–25 + UPS $9.11) |
| – | Customs duty, IGST, clearance | paid to the courier | $0 duty-free threshold | 500–1,500 E |
| 50 (5 × 10) | Kailh MX hot-swap sockets CPG151101S11 | `Kailh hot swap socket MX` (meckeys.com) | It must be **MX**, not Choc. White is fine because the colour doesn't matter. | 380 O |
| 100 | 1N4148W SMD diodes | `1N4148W SOD-123` (Robu R193213, LCSC C81598) | The package must be **SOD-123**, not SOD-323 and not MiniMELF. 42 are needed; spares cost almost nothing. | ≈ 100 O |

Genuine Kailh sockets are **discontinued on LCSC** (C2803348 is out of stock). Buy them from Meckeys.

**RGB lights (part of the main build).** The Corne Cherry v3 PCB has **27 LED footprints per half**: 6 underglow (WS2812B 5050, on the bottom, shining down) and 21 per-key (SK6812MINI-E, reverse-mounted in a cut-out under each switch, shining up). They are one data chain per half, and **the underglow LEDs come first**, so all 6 must be fitted or the per-key LEDs stay dark. They are soldered when the PCBs arrive, so they belong in this stage.

| Qty | Item | Search | Check | ₹ |
|---|---|---|---|---|
| 50 | SK6812MINI-E reverse-mount RGB LEDs (42 + 8 spares) | `SK6812 MINI-E` (Meckeys, Robu, Amazon.in; or LCSC C5149201 if you place an LCSC order) | It must say **MINI-E** (4 bent legs at the sides). Not plain SK6812MINI, not 5050. Bare parts, not on a strip. | 500–1,000 E (LCSC ≈ $0.05–0.09 each, search snippet only) |
| 20 | WS2812B 5050 SMD LEDs (12 + 8 spares) | `WS2812B 5050 SMD LED chip` (Robu, Robocraze, Amazon.in) | **Bare 5 × 5 mm 4-pad chip.** Not the round breakout module and not a strip piece. | 160–300 E |

**Option A switch plate.** Add the official FR4 plate to the same JLCPCB order (see the step-by-step below):

| Qty | Item | Search | Check | ₹ |
|---|---|---|---|---|
| 5 | Corne v3 FR4 switch plate *(option A)* | `plates-top-gerber.zip` from the same release, 1.6 mm FR4 | One design; flip one plate for the right half. Skip it for Rev C. | 800–1,500 E (added to the same order, shipping shared) |

Stage 3 with LEDs: ≈ ₹3,510–6,300 (+ ₹800–1,500 for the option A plate).

## Stage 4: the day JLCPCB ships the PCBs (≈ ₹1,650–3,000 Rev C; ≈ ₹1,450–2,700 option A)

| Qty | Item | Search | Check | ₹ |
|---|---|---|---|---|
| 2 strips | Round female headers, 40-pin | `40 pin round female header 2.54` (Zbotic AI3985) | Round (turned) contacts. Cut them into 4 × 12-pin pieces. | 59 O |
| 2 strips | Round **male** pins | `round male header 2.54 machine pin` | Must fit the round sockets. Free alternative: clipped 1N4148 legs | 0–120 E |
| 1 strip | Female header (OLED socket) | `40x1 female berg strip` | Cut 2 × 4-pin pieces from it | 12 O |
| 30 | M2 heat-set inserts *(Rev C only)* | `M2 heat set insert 3.2mm OD` | **OD 3.2 mm**, length 3–4 mm. 20 are used. | 250 E / 959 O (Robu 500-pc kit) |
| 30 | M2 × 12 screws *(Rev C only)* | `M2 x 12 socket head screw` | **M2 × 12, socket head or pan head, NOT countersunk.** 10 per half go in from below. A 10 mm screw is too short and a 14 mm screw bottoms out. | 150–300 E |
| 1 sheet | 1.5 mm PORON, silicone or EVA, self-adhesive | `PORON sheet 1.5mm`, `EVA foam tape 1.5mm` | Cut 32 strips of about 3 × 12 mm (16 per half). *(Rev C only; option A uses a few scraps as a battery pad)* | 150–300 E |
| 12 | 10 mm rubber feet *(Rev C only)* | `3M bumpon 10mm` | 10 are used | ≈ 100 E |
| 20 | M2 × 15 hex standoffs, female–female *(option A)* | `M2 x 15 brass standoff female female` | **Hex ≤ 3.5 mm across flats** (they sit in the PCB's 4.3 mm holes). 14 are used: 10 under the PCB, 4 for the OLED covers. | 150–300 E |
| 25 | M2 × 5 screws *(option A)* | `M2 x 5 socket head screw` | 18 used: switch plate, cover standoffs, cover top | 80–150 E |
| 25 | M2 × 6 screws *(option A)* | `M2 x 6 socket head screw` | 18 used: bottom plate, battery stops, switch holder | 80–150 E |
| 12 | Rubber feet ≥ 3 mm tall *(option A)* | `rubber bumper feet 8mm self adhesive` | **At least 3 mm tall**, so the screw heads under the plate don't touch the desk. 10 are used. | ≈ 100 E |
| 1 | Double-sided foam tape 0.5–1 mm *(option A)* | `double sided foam tape 1mm` | Holds the battery on the acrylic | ≈ 80 E |
| 4 | Reset button, 2-pin tactile | `6x3.5 2 pin tactile switch` | Legs 6.5 mm apart (RSW1). Strongly recommended | 20–50 E |
| 1 | 1.5 mm hex key (or #1 Phillips) | `1.5 mm allen key` | For the M2 socket-head (or pan-head) screws | 50–100 E |
| 0–14 | Optional accent DSA caps (grey outer columns, orange thumbs) | `blank DSA keycaps grey` | Looks only; not in the total | E |
| 40 + 2 | Blank DSA PBT keycaps, black: 40 × 1u + 2 × 1.5u | `YMDK DSA blank PBT black ergo` (Amazon.in); Meckeys 1u sets | Check that the set lists 1.5u caps. The Meckeys 1.5u is out of stock. | 760 O + 80–200 E |

**Before the Rev C case is printed, measure.** (Option A doesn't need this; its cover standoffs are M2 × 15 for standard headers, M2 × 12 for low-profile.)
1. Plug a controller into its sockets and the OLED into its 4-pin header, on a spare PCB.
2. Measure **X** = PCB top to controller underside (must be **≥ 3.4 mm**, because the USB-C hangs under the board) and **Y** = PCB top to OLED module underside.
3. Choose the folder (see `cad/README.md`):
   - X 7.0–8.7, Y 10.0–11.5, Y − X ≥ 2.5 (standard headers, the ones listed here): `cad/out/standard-headers/` (**recommended**, tower 29.9 mm).
   - X 3.4–5.5, Y 6.0–7.5, Y − X ≥ 2.5 (Mill-Max 315 low-profile): `cad/out/lowprofile/` (tower 25.9 mm).
   - Otherwise: `ECLIPSE_CTRL_SOCKET_H=X ECLIPSE_OLED_H=Y sh cad/run_all.sh`.

## Stage 5: also the day JLCPCB ships (≈ ₹1,350–2,550)

The battery is needed during soldering (guide Chapter 8, group 5), and a laser shop needs 1–3 days.

| Qty | Item | Search | Check | ₹ |
|---|---|---|---|---|
| 2 | Protected 3.7 V LiPo, **603048** (6 × 30 × 48 mm, ~900 mAh) | `603048 lipo protected JST PH 2.0`, `603048 900mAh lipo`, `603050 1000mAh lipo` (Robu, Robocraze, Amazon.in) | It must have a **protection PCB**. **Measured with tape and board: max 31 × 52 × 6.5 mm (Rev C) or 31 × 50 × 6.5 mm (option A).** Width matters most: a 34 mm-wide 603450 covers an underglow LED, so don't buy it. 603050 is fine if its measured length fits. Old 402030 cells still work but last only 2–5 h with lights. | 700–1,400 E (not verified on a listing) |
| 5 pairs | JST-PH 2.0 pigtails | `JST PH 2.0 2 pin connector with wire` | **PH 2.0 mm pitch**, not XH 2.5 and not 1.25 mm. **Always needed**: the socket side goes to the switch and B−; with bare leads the plug side goes on the battery. | 55 O |
| 4 | SPDT slide switch, 12 × 4 mm | `SPDT slide switch 3 pin SS12D00` (Robocraze) | Body about 12 × 4 mm, 2.54 mm pins. It must fit the case pocket (13 × 4.6 × 5.5 mm) or the option A printed holder. | 64 O |
| 2 | Polycarbonate plate, 1.5 mm *(Rev C only, optional)* | local laser shop, bring `cad/out/standard-headers/plate-L/R.dxf` | 1.5 mm thick, 14.0 mm square holes. If no shop cuts PC: FR4 or aluminium, or keep the printed plate | 300–800 E |
| 2 | Smoked acrylic OLED window, 1.5 mm *(Rev C only)* | same shop, `oled-cover-L/R.dxf` | 15 × 42 mm | not estimated |
| 1 roll | Kapton tape 10–20 mm | `kapton tape` | Over the cell top and the PCB joints above the battery (both options) | ≈ 150 E |
| 1 m each | Silicone wire, red + black: 28 AWG (Rev C) or 30 AWG (option A) | `28 AWG silicone wire`, `30 AWG silicone wire` | Option A wires go through the 1.2 mm holes, so 30 AWG | ≈ 60 E |
| 2 | Clear acrylic bottom plate, 3 mm *(option A)* | local laser shop, bring `cad/out/sandwich/bottom-plate-L/R.dxf` and `LASER-CARD.md` | **Clear** so the underglow shows. 9 holes of 2.4 mm each. | 300–600 E |
| 2 | Smoked acrylic OLED cover, 2 mm *(option A)* | same shop, `cad/out/sandwich/oled-cover-L/R.dxf` | 20 × 60 mm | 100–200 E |

**Battery polarity.** Clone batteries and JST leads have **no standard colour order.**
1. Before anything is soldered to the PCB, plug the battery into the keyboard-side pigtail and set the meter to DC volts.
2. Measure at the far (loose) ends of that pigtail, red probe on the wire you think is +.
3. The meter should read **+3.7 to +4.2 V**. If it reads −3.8 V, the wires are swapped. Mark the + wire.
4. First plug-in after soldering: switch **OFF**, measure at switch COM (3.7–4.2 V) before switching ON.

Diagram 06 shows this step by step.

---

## JLCPCB step-by-step (Corne Cherry v3)

1. **Download the right file.** Use the release from the **v3 tag, not `main`.** The `main` branch is Corne v4.x (RP2040, no Pro Micro). Its `production_files/GERBER-corne-cherry.zip` is the **wrong board.**
   - Release: https://github.com/foostan/crkbd/releases/tag/corne-cherry-v3.0.1
   - File: `corne-cherry-gerber.zip`, https://github.com/foostan/crkbd/releases/download/corne-cherry-v3.0.1/corne-cherry-gerber.zip (HTTP 200).
     - SHA-256: `4290c2878d2ecd83f8ac4ca03ab3a01dcbe918127cc839ec5139fb1a2630696e`
     - Contains 11 gerber and drill files.
   - Source tree: https://github.com/foostan/crkbd/tree/v3-final (commit `fbb146fe37`).
   - The same release has `plates-top-gerber.zip` and `plates-bottom-gerber.zip`. **Option A uses `plates-top-gerber.zip`** (FR4 switch plate, same JLCPCB settings, 1.6 mm, any colour). The bottom plate is clear acrylic from a laser shop instead of `plates-bottom-gerber.zip`, so the underglow shows. Rev C doesn't need either.
2. Go to https://jlcpcb.com, click **Order now**, and upload the zip **unopened**.
   - The viewer should show **one board of about 275.5 × 105.6 mm** containing **both halves** (left and right). This agent measured that from the Edge_Cuts gerber.
3. Set these options and leave everything else at its default:
   - Base material: **FR-4**
   - Layers: **2**
   - Dimensions: auto-detected, about 275.5 × 105.6 mm
   - PCB qty: **5**. That is the minimum, and gives 5 panels = 5 left + 5 right halves.
   - Product type: Industrial/Consumer
   - Different design: **1**
   - Delivery format: **Single PCB**
   - PCB thickness: **1.6 mm**
   - PCB colour: **Black** (looks nice). Green is cheapest and fastest. Any colour except green or black may add days.
   - Silkscreen: white
   - Surface finish: **HASL lead-free** (plain HASL is fine too)
   - Outer copper weight: **1 oz**
   - Via covering: tented
   - Remove order number: leave the default ("No"). "Specify a location" is free but needs a `JLCJLCJLCJLC` marker in the silkscreen, which these gerbers don't have; "Yes" costs extra.
   - PCB assembly / stencil: **No**
4. **Possible engineering note.** JLC's reviewer may flag the 2-half panel as "multiple designs" and charge a panel fee or ask for confirmation.
   - Reply that it is a single design from the original Corne release.
   - Many Corne v3 builders order this file as-is. This is **unverified for this exact order.**
5. **Price.**
   - A 135 × 95 mm board, qty 5, was observed at **$10.20**. A 100 × 100 board is **$4**.
   - This panel is bigger (about 0.029 m² each), so expect **roughly $12–25 for 5 panels** (E). Check the quote page before paying.
   - **The SPEC's "$2–5" is wrong for this board size.**
6. **Shipping to India** (observed for a small order): UPS ≈ **$9.11**, Global Standard/E-POST ≈ $10.39, DHL ≈ $24.30, FedEx ≈ $25.50.
7. **Customs (India).**
   - The duty-free threshold is **$0**, so any order *can* be charged duty plus IGST at delivery.
   - Budget **₹500–1,500** (E) for customs or courier clearance fees.
   - Couriers (DHL/UPS/FedEx) ask for **KYC**: Aadhaar/PAN, sent by email or WhatsApp link. Respond quickly, or the parcel waits.
   - JLC's customs help page: https://jlcpcb.com/help/article/customs,-duties-and-taxes
8. **Total Stage 3 PCB budget:** ≈ $21–34 ≈ **₹1,850–3,000** (E, at ₹88/USD), **plus ₹500–1,500** customs/clearance.

---

## Tools: buy or borrow

| Tool | Must-have spec | Buy / borrow | ₹ |
|---|---|---|---|
| Temperature-controlled iron (T12 station, Pinecil or Noel 90 W) | Adjustable temperature (set 330–350 °C); fine conical or 1–2 mm bevel tip. **Not** a 12 V micro iron. | **Buy** if you plan to keep building. Borrow otherwise. | 2,154 O (Noel 90 W) to 2,499 (YIHUA T12, snippet) |
| Flux pen (951 / no-clean) | Real flux, not an empty refill pen | **Buy** (it gets used up) | 169 O |
| Solder 0.6–0.8 mm, flux-core | 63/37 is easiest | **Buy** | 269 O |
| Multimeter | **Continuity beep + diode mode + DC V** | Borrow if a friend has one, otherwise buy | 545 O (MetroQ MTQ-111) |
| ESD fine tweezers | Pointed tip | **Buy** | 147 O |
| Desolder wick 2 mm | | **Buy** | 29 O |
| Flush cutter | | Borrow or buy | 89 O |
| Helping hands / PCB holder | | Borrow (Blu-Tack works) | 0–300 E |
| Brass tip cleaner | | Buy (often comes with the iron) | 100 E |
| Heat-set insert tip (or use the iron's conical tip) | M2 tip | Optional | 150–300 E |
| Isopropyl alcohol 99% + old toothbrush | | Buy (chemist) | 100–150 E |
| Small fume fan / open window | | Borrow / free | 0 |

## Budget summary (₹, E where noted)

| Stage | Low | High |
|---|---|---|
| 1 (incl. solder, flux, tweezers) | 2,800 | 3,500 (3rd controller) |
| 2 (incl. tools, calipers) | 5,400 | 5,900 |
| 3 (incl. customs and the 70 LEDs) | 3,510 | 6,300 |
| 3a, option A FR4 plate | 0 (Rev C) | 1,500 |
| 4 | 1,450 | 3,000 |
| 5 | 1,350 | 2,550 |
| Shop shipping, about 4 shops | 300 | 600 |
| **Total (Rev C battery, with RGB, sum of rows)** | **≈ 14,810** | **≈ 23,350** |

**The total can exceed the ₹15,000 target.** To stay under it:
- Borrow the iron and multimeter (saves about ₹2,700).
- Buy a small insert pack instead of the 500-pc kit (saves about ₹700).
- Skip the 3rd controller and move the pins instead (saves ₹699).
- Rev C: keep the printed plate instead of a laser-cut one (saves ₹300–800). Option A: print the switch plate in PETG instead of the FR4 one (saves ₹800–1,500).
- Noel 90 W iron instead of the T12 (saves ₹345); borrow calipers (₹300–400).
- Diode legs instead of round male pins (₹60–120).
- With the first two levers, the range is about ₹11,400–19,600 (RGB and the 900 mAh cells included).
- The bigger battery adds about ₹400–800 over the old 4 mm cells.
- RGB adds about ₹660–1,300. Leaving the LEDs out saves that, but the guide treats them as part of the build.

---

## Link check (curl, 2026-12-14)

| URL | Result |
|---|---|
| github.com/foostan/crkbd/releases/tag/corne-cherry-v3.0.1 | 200 |
| …/releases/download/corne-cherry-v3.0.1/corne-cherry-gerber.zip | 200 (zip verified, SHA above) |
| github.com/foostan/crkbd/tree/v3-final | 200 |
| jlcpcb.com | 200 |
| jlcpcb.com/help/article/how-to-order-pcb | **404**, not cited |
| jlcpcb.com/capabilities/pcb-capabilities | 200 |
| lcsc.com product pages C81598, C2803348 | 200 |
| probots.co.in, computechstore.in, meckeys.com, industrybuying.com | 200 |
| robocraze.com product pages | 200 earlier, then **429** (rate-limited); the search API worked |
| robu.in | **403** to curl (bot block). Prices come from the sourcing agent's browser session. |
| amazon.in | **202/503** to curl (bot wall). The Amazon rows are from a search index and are unverified. |
| nicekeyboards.com/docs/nice-nano/*, zmk.dev, docs.zephyrproject.org | 200 (see `breadboard/PINOUT.md`) |
