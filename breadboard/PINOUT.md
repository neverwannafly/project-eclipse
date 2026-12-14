# nRF52840 "Pro Micro / nice!nano v2 compatible" — pinout, power, clone caveats

Project Eclipse 42 Rev B · electronics agent · researched 2026-12-14.
Everything marked **[verified]** was read from the source named next to it (I fetched it with curl).
**[unverified]** means community knowledge or my inference, not checked on a real board.

## Sources (all fetched 2026-12-14)

| # | Source | HTTP |
|---|---|---|
| S1 | nice!nano docs home: https://nicekeyboards.com/docs/nice-nano/ | 200 |
| S2 | nice!nano pinout + schematic (v2 pinout image): https://nicekeyboards.com/docs/nice-nano/pinout-schematic | 200 |
| S3 | nice!nano getting started: https://nicekeyboards.com/docs/nice-nano/getting-started | 200 |
| S4 | nice!nano FAQ: https://nicekeyboards.com/docs/nice-nano/faq | 200 |
| S5 | nice!nano troubleshooting (bootloader re-flash): https://nicekeyboards.com/docs/nice-nano/troubleshooting | 200 |
| S6 | Zephyr board doc `promicro_nrf52840`: https://docs.zephyrproject.org/latest/boards/others/promicro_nrf52840/doc/index.html | 200 |
| S7 | joric nRFMicro wiki "Alternatives" (clone notes): https://github.com/joric/nrfmicro/wiki/Alternatives | 200 |
| S8 | ZMK source, nice!nano board: `app/module/boards/nicekeyboards/nice_nano/arduino_pro_micro_pins.dtsi`, `nice_nano-pinctrl.dtsi`, `app/boards/nicekeyboards/nice_nano/nice_nano_nrf52840_zmk_2_0_0.overlay` (github.com/zmkfirmware/zmk, branch main) | 200 |
| S9 | ZMK source, corne shield: `app/boards/shields/corne/corne.dtsi`, `corne_left.overlay`, `corne_right.overlay` | 200 |
| S10 | Corne Cherry v3 build guide: https://github.com/foostan/crkbd/blob/main/docs/corne-cherry/v3/buildguide_en.md | 200 (429 rate-limit on a later re-check) |
| S10b | crkbd tag **v3-final** (commit fbb146fe37) — use this, NOT `main` (main is v4.x / RP2040): https://github.com/foostan/crkbd/tree/v3-final · gerbers: https://github.com/foostan/crkbd/releases/tag/corne-cherry-v3.0.1 | 200 |
| S11 | Corne Cherry v3 KiCad PCB, tag `v3-final`: `corne-cherry/pcb/corne-cherry.kicad_pcb` (title block rev 3.0.1) | 200 |

No seller page for an Indian clone listing could be read with curl (robu.in 403, Amazon.in 503/202 bot wall), so
**the exact clone you receive is unverified** — run the checks in "First-day checks" below.

## Pin table

Orientation: **component side up, USB-C at the top** (like the S2 image).
"Pro Micro #" is the number ZMK uses in `&pro_micro N` (S8). nRF names verified in S8 `gpio-map`.

| Left column (top→bottom) | nRF GPIO | | Right column (top→bottom) | nRF GPIO |
|---|---|---|---|---|
| **B− pad** (extra hole above pin 1) | GND | | **B+ pad** (extra hole above RAW) | battery + |
| 1 (TX) | P0.06 | | **RAW** | = battery + ("BATTERY+" in S2 image) |
| 0 (RX) | P0.08 | | GND | – |
| GND | – | | **RST** | reset (tap to GND) |
| GND | – | | **VCC** | 3.3 V **out**, switched by P0.13 |
| 2 (SDA) | P0.17 | | 21 | P0.31 |
| 3 (SCL) | P0.20 | | 20 | P0.29 |
| 4 | P0.22 | | 19 | P0.02 |
| 5 | P0.24 | | 18 | P1.15 |
| 6 | P1.00 | | 15 | P1.13 |
| 7 | P0.11 | | 14 | P1.11 |
| 8 | P1.04 | | 16 | P0.10 |
| 9 | P1.06 | | 10 | P0.09 |
| bottom edge extras: P1.01, P1.02, P1.07 | | | back side pads: SWD, SWC (debug) | |

ZMK facts [verified S8]: I²C0 = SDA P0.17 (pin 2), SCL P0.20 (pin 3). User LED = P0.15 (not on a pin).
Battery is measured through VDDH (`zmk,battery-nrf-vddh`), not a pin.

### How this project uses the pins

| Use | Pins | Source |
|---|---|---|
| Breadboard macropad (05) | rows 4, 5 (P0.22, P0.24) · cols 21, 20, 19 (P0.31, P0.29, P0.02) · `col2row` · OLED SDA 2 / SCL 3 / VCC / GND | firmware `eclipse_bb` overlay (docs/handoff/firmware.md) |
| Corne v3 (both halves) | rows 4 5 6 7 · left cols 21 20 19 18 15 14 · right cols 14 15 18 19 20 21 · `col2row` · OLED SDA 2 / SCL 3 | [verified S9] |
| Corne v3 PCB nets | pin 1/TX → `LED` (RGB data: 6 underglow + 21 per-key per half, see guide 8.5 / 9.7) · pin 0/RX → `data` (TRRS) · VCC → OLED VCC + TRRS · RST → reset button · **RAW → nothing** | [verified S11] |

## Power: B+/B−, RAW, VCC

* **B+ / B− pads** are two extra through-holes at the USB end. S4: *"each has an individual Li-Po battery connected
  to it via 2 extra pins at the top of the board (called B+ and B-)"*. S3: *"If you choose to solder your battery, use
  the B+ and B- pins. B+ is for the positive, red wire, and the B- pin is for the negative, black wire."* [verified]
* **Do not put header pins in B+/B−** — S3: *"make sure the B+ and B- pins are not being put into the socket"*. [verified]
* **RAW**: the S2 v2 pinout image labels both the B+ pad and the RAW pin "BATTERY+". So on a genuine v2, RAW = B+.
  [verified from image] On a clone, **check continuity B+ ↔ RAW before relying on it** [unverified per clone].
  Never feed 5 V into RAW; never connect the battery to VCC.
* **VCC** is a 3.3 V *output* (S1: *"3.3V out of the VCC pin to power external features"*). It is cut by a MOSFET
  controlled by **P0.13**. ZMK drives P0.13 `GPIO_ACTIVE_HIGH` (S8 overlay `EXT_POWER control-gpios = <&gpio0 13
  GPIO_ACTIVE_HIGH>`) → **P0.13 high = VCC on, low = VCC off**. The S2 image agrees ("When P0.13 is set low, it will
  shut off power to the 3.3V VCC pin"). Note: the S2 *text* says "shuts off the power to VCC when you set it to high"
  — that sentence contradicts the image and ZMK; trust ZMK. The OLED is powered from VCC, so if ZMK turns external
  power off the OLED goes dark (expected).
* **Charging** (nice!nano v2): S1 *"two settings, one with a charge rate of ~100 mAh which suits a battery from 100 mAh
  up to 500 mAh … (In reality the actual charge rate is ~85 mAh …)"*; a **BOOST** solder jumper on the back raises it
  to ~500 mA — S2: *"Only do this if your battery is larger than 500mAh"*. S4: *"charge the Li-Po at a rate of
  100mA"*. → Our 300–500 mAh cells: **leave BOOST open.** [verified]
* **Reset / bootloader**: S3 *"double tap reset … double tap RST and GND pins … show up … as a USB storage device named
  'NICENANO'"*; flash by copying a `.uf2`. Bootloader = Adafruit nRF52 UF2. [verified]

## Clone caveats (nice!nano v2 "compatible" / "Pro Micro nRF52840" / "SuperMini")

From S7 (joric wiki, section *SuperMini NRF52840*) unless stated:

1. **Same pinout as nice!nano v2**, "Works in ZMK as nice_nano_v2" — but different parts: charger LTH7R or TP4054,
   external 3.3 V LDO (ME6217), ceramic chip antenna. [S7]
2. **Charge current**: SuperMini has a charger *"boost jumper (100mA to 300mA)"* (a 0 Ω 0402 resistor on the back).
   Your clone may differ — read the listing; assume ~100 mA and keep the battery ≥ 100 mAh. [S7, clone-specific]
3. **LED colours swapped**: *"LED colors are swapped, RED is Bluetooth (user LED), BLUE is charger, should be vice-versa.
   Still an issue in 2026."* Genuine nice!nano: blue = user LED, orange = charge (S1). Don't panic if colours differ. [S7]
4. **Battery % while charging is wrong**: *"VDDH switches to 5V so there's no way to measure battery on charging"*. [S7]
5. **Sleep current**: early batches leaked ~700 µA with VCC off (wrong pull-up, *"factory-fixed in Apr 2024"*); some late
   batches use silicon instead of Schottky diodes (*"60 uA leak instead of 4 uA"*). Battery life varies by batch. [S7]
6. **Reliability**: the wiki quotes a user: *"You're essentially playing Russian roulette with whether they'll be
   functional on arrival"*. Test each board on the breadboard (diagram 05) **before** soldering anything to it. [S7]
7. **Power-cycle after flashing**: wiki entry 2026-03-03 *"you should power-cycle the board after flashing, to re-enable
   deep sleep"*. [S7]
8. **Battery-pad silk on other form factors can be wrong** (the XIAO-style "MINI nRF52840" had B+/B− swapped in spring 2025
   batches). Our Pro Micro-shaped clone: still **measure** — diagram 06 panel B. [S7]
9. **Antenna**: the antenna is at the end opposite the USB-C. On the Corne the controller sits face-down under the OLED;
   keep the battery, screws and any metal away from that end, and don't cover it with copper tape. [inference, unverified]
10. **Bootloader check (do this on day 1)**: double-tap RST→GND. A drive appears (nice!nano: `NICENANO`). Open
    `INFO_UF2.TXT` and note the bootloader version and SoftDevice. ZMK's nice_nano layout starts the app at 0x26000
    (S8 `nice_nano.dts` partitions), i.e. it expects the **S140 6.1.1** SoftDevice layout used by the nice!nano
    bootloader (S5 file name `nice_nano_bootloader-0.6.0_s140_6.1.1`; S6 recovery uses `…-0.9.2_s140_6.1.1.hex`).
    If ZMK flashes but never boots, re-flash the nice!nano bootloader per S5 (`adafruit-nrfutil … --touch 1200`).
    Fully bricked → SWD with a J-Link/ST-Link (S5) — unlikely, but that's the escape hatch. [verified docs, clone behaviour unverified]
11. **Never plug a TRRS cable** between halves with batteries connected — S4: *"using a TRRS jack with the batteries still
    connected is strongly discouraged … can cause a short circuit and damage the IO pins"*. We skip the TRRS jack. [verified]

## First-day checks for each clone (5 minutes, before soldering)

1. USB-C to the Mac → a LED lights. Double-tap RST↔GND with tweezers → drive appears. Read `INFO_UF2.TXT`.
2. Multimeter continuity: **B+ pad ↔ RAW pin** (expect beep), **B− pad ↔ GND pin** (expect beep).
3. Flash the ZMK macropad build from `firmware/zmk-config` → keys type over USB (diagram 05).
4. Only then solder headers for the breadboard / think about sockets.

## Corne v3 + nice!nano battery wiring (the "inline slide switch" mod)

What the sources say:

* The **Corne Cherry v3 build guide (S10) has no battery, power switch or battery pads at all** — it is a wired
  (Pro Micro + TRRS) design. Its part list has ProMicro ×2, TRRS jack ×2, reset switch ×2, 42 diodes ("SMD Only
  (SOD-123 Package)"), 42 PCB sockets, keycaps "1u 40 pcs, 1.5u 2 pcs". The controller is mounted *"with components facing PCB"* (face-down). [verified S10]
* In the v3 KiCad file the Pro Micro footprint pad 24 (**RAW**) is on net `Net-(U1-Pad24)` with only that one pad —
  **RAW is not connected to anything on the Corne PCB** (same for U2 on the right). [verified S11]
* nice!nano docs (S1): *"The simplest, and ultimately least preferred way, given that you cannot easily unplug or switch
  off the battery is to simply hardwire the battery to the two pad +/- on the top of the nice!nano."* S1 prefers a
  battery disconnect switch ("This also adds the nice feature of having the keyboard stay off when jostled in a bag").
  [verified]

So the build uses this **common mod [community practice — not in the Corne guide, unverified by us on hardware]**:

```
battery red ──(JST-PH 2.0 plug/socket)── slide switch COM (middle pin)
                                         slide switch pin 1 ── controller B+ pad
battery black ─(JST-PH 2.0)──────────────────────────────── controller B− pad (= GND)
```

* Option A (default, matches nice!nano docs): wires to the controller's **B+/B− pads**. With the controller face-down
  on the Corne, B+ is the extra hole next to **RAW** (left column as seen from the top), B− next to **pin 1/TX**.
* Option B: because Corne's RAW hole is unconnected, the switched red wire can go to the **RAW socket leg on the
  bottom of the PCB** and black to a GND leg — *only after* the B+↔RAW continuity check on your clone. This keeps the
  controller unpluggable.
* Side effect of an inline switch: the charger reaches the battery **only while the switch is ON** (switch ON + USB
  = charging).
* Polarity: JST-PH red/black order is **not standardised between sellers** (S3: *"double or even quadruple check the
  polarity of the JST connector … Some batteries come with positive on the first pin and some come with negative on the
  first pin"*). Measure with the multimeter before soldering (diagram 06).

## Corne v3 OLED header (J2/J4)

KiCad pad order, front view, left→right: **SDA, SCL, VCC, GND** (J2 pads 1–4 at x = 0, 2.54, 5.08, 7.62 mm; same for J4).
[verified S11] OLED modules print their own order (often GND VCC SCL SDA): match **by name**, then check with the
multimeter that the header's GND hole beeps to a controller GND pin before soldering the module.
