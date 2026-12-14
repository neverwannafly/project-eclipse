# 01_one_key — read one button, debounced

## What you need
- Arduino Uno R3 (or clone) + USB cable
- 1 push button (the 4-legged tactile kind), breadboard, 2 jumper wires

## Wiring (pin by pin)
| From | To | Notes |
|---|---|---|
| Button leg A | Uno **D2** | |
| Button leg B | Uno **GND** | use a leg on the *other side* of the button |

A 4-leg tactile button has two pairs of legs that are always connected to each
other. Put the button across the breadboard's middle gap and use one leg from the
left side and one from the right side. If the button seems "always pressed",
rotate it 90°.

No resistor: the sketch turns on the Uno's internal pull-up (`INPUT_PULLUP`).

## Upload
1. Open `01_one_key.ino` in the Arduino IDE.
2. Tools → Board → **Arduino Uno**; Tools → Port → the port that appears when you plug in the Uno.
3. Click **Upload** (→ arrow).
4. Tools → **Serial Monitor**, set the speed (bottom right) to **115200 baud**.

## What you should see (Serial Monitor)
```
01_one_key ready. Press the button on D2.
pressed   (#1)
released
pressed   (#2)
released
```
Exactly **one** `pressed` and **one** `released` per press — that is debouncing working.
The orange **L** LED on the Uno lights while the button is held.

## If it doesn't work
- Nothing printed at all → wrong baud rate (must be 115200) or wrong Port.
- `pressed` appears without touching anything / stays pressed → the two legs you used are internally connected; rotate the button 90°.
- Several `pressed` lines per press → change `DEBOUNCE_MS` from 10 to 20.
