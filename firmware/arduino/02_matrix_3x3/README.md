# 02_matrix_3x3 — 9 keys on 6 pins (with diodes)

This is exactly how a keyboard works: keys sit where a **row** wire crosses a
**column** wire. The Corne does the same with 4 rows × 6 columns per half.

## What you need
- Arduino Uno, breadboard, jumpers
- 9 push buttons
- 9 × **1N4148** diodes (small glass, orange/red body, black stripe on one end)

## Wiring (pin by pin)
| Uno pin | Wire name | Connects to |
|---|---|---|
| **D2** | Row 1 (R1) | the stripe end of the diodes of keys R1C1, R1C2, R1C3 |
| **D3** | Row 2 (R2) | the stripe end of the diodes of keys R2C1, R2C2, R2C3 |
| **D4** | Row 3 (R3) | the stripe end of the diodes of keys R3C1, R3C2, R3C3 |
| **D5** | Column 1 (C1) | one leg of keys R1C1, R2C1, R3C1 |
| **D6** | Column 2 (C2) | one leg of keys R1C2, R2C2, R3C2 |
| **D7** | Column 3 (C3) | one leg of keys R1C3, R2C3, R3C3 |

Each key (for example R2C3):
```
 D7 (column C3) ──── [button] ────▶|──── D3 (row R2)
                                 diode
                          black stripe toward the ROW
```
- No resistors needed (columns use the internal pull-up).
- Nothing connects to 5 V or GND.

> The diode direction here (stripe toward the row) is the same as on the Corne
> PCB and the nRF52840 breadboard pad (ZMK calls it `col2row`).

## Upload
Same as sketch 01: open `02_matrix_3x3.ino`, board **Arduino Uno**, Upload,
Serial Monitor at **115200 baud**.

## What you should see (Serial Monitor)
```
02_matrix_3x3 ready. Press any of the 9 keys.
R1 C1 down
R1 C1 up
R2 C3 down
R2 C3 up
```
Press three keys at once (say R1C1, R1C2, R2C1): you get exactly three `down`
lines — no fourth. That is the diodes doing their job (see sketch 03).

## If it doesn't work
- One whole row never reacts → that row wire is not on D2/D3/D4, or all its diodes are reversed.
- A key reports the wrong name → its column or row wire goes to the wrong pin; fix the table above.
- A key never reacts → its diode is backwards (stripe must face the row) or the button legs are the always-connected pair (rotate 90°).
