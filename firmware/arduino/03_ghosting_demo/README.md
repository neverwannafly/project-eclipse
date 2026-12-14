# 03_ghosting_demo — why keyboards need diodes

## Wiring
**Exactly the same as `02_matrix_3x3`** (rows D2/D3/D4, columns D5/D6/D7, one
1N4148 per key, black stripe toward the row).

For part B you will temporarily replace 4 diodes with plain jumper wires.

## Upload
Open `03_ghosting_demo.ino`, board **Arduino Uno**, Upload, Serial Monitor **115200 baud**.

## Part A — with diodes
Hold **R1C1**, **R1C2** and **R2C1** together.

What you should see:
```
     C1 C2 C3
R1    #  #  .
R2    #  .  .
R3    .  .  .
```
Three `#` — correct.

## Part B — without diodes (the ghost)
1. Unplug the Uno's USB cable (always change wiring with power off).
2. For keys R1C1, R1C2, R2C1 **and R2C2**, pull out the diode and put a jumper
   wire in the same two holes.
3. Plug USB back in, open the Serial Monitor.
4. Hold R1C1, R1C2 and R2C1 again (do **not** touch R2C2).

What you should see:
```
     C1 C2 C3
R1    #  #  .
R2    #  #  .
R3    .  .  .
!! rectangle R1/R2 x C1/C2 - if you hold only 3 of these, the 4th is a GHOST
```
**R2C2 shows as pressed although you never touched it.** That is ghosting:
current sneaks backwards through the three held keys. A diode only lets current
flow one way, which blocks the sneak path. The Corne PCB has one diode per key
(the tiny SOD-123 parts you will solder) for exactly this reason.

5. Put the diodes back (stripe toward the row) before moving on.

## If it doesn't work
- Part B shows no ghost → check you replaced the diodes of all four keys (R1C1, R1C2, R2C1, R2C2), not just three.
- Part A already shows a ghost → a diode is shorted or missing; check each one.
