# Print card - Eclipse 42 keyboard (2 halves) - Rev C

Thank you for printing this! Nothing here has been printed before. The owner builds in one of two ways, and each
needs different prints. **Ask the owner which option, and fill in the blank below.**

**Option: ____  (A = sandwich, the first build / B = Rev C case)**

---

## Option A - "sandwich" build (small parts only, about 1 hour of printing)

The keyboard has no printed case: a clear acrylic bottom plate, brass standoffs and a switch plate.
You print only small parts, all from `cad/out/sandwich/`.

| File | Qty | On the bed | Supports | Notes |
|---|---|---|---|---|
| `battery-stop-rear-L.stl`, `battery-stop-rear-R.stl` | 1 each | flat side down (as exported) | none | 3 mm tall battery end stops |
| `battery-stop-front-L.stl`, `battery-stop-front-R.stl` | 1 each | flat side down | none | |
| `switch-holder-L.stl`, `switch-holder-R.stl` | 1 each | as exported: open pocket down, 1.2 mm roof up | none (the roof bridges 4.6 mm) | holds the slide switch |
| *only if the laser shop can't cut it:* `oled-cover-L.stl`, `oled-cover-R.stl` | 1 each | flat | none | 2 mm OLED / controller cover |
| *only if the owner has no FR4 / metal plate:* `switch-plate-L.stl`, `switch-plate-R.stl` | 1 each | flat | none | 1.5 mm switch plate, PETG |

Settings: PETG, **clear or translucent** for the stops and holder (they sit under the clear bottom plate and pick up the
underglow), 0.2 mm layers, 4 walls, 100 % infill (they are tiny). The switch plate, if printed: PETG, 0.2 mm, 4 walls,
40 % infill, **check one switch clicks in** first.

The holes in the stops and the holder are 1.8 mm pilot holes: the owner drives M2 x 6 screws into them from below. Do not drill them out.

---

## Option B - Rev C enclosed case (about a weekend of printing)

### Which folder?
The owner fills this in after measuring (guide 7.1, or `cad/README.md`, "Which folder do I print?"):

**Tub, ring and frame from folder: `cad/out/________________________/`**

- The default is `cad/out/standard-headers/` (**recommended**).
- Use `cad/out/lowprofile/` only if the owner bought Mill-Max low-profile sockets.
- The coupon, plate and tent foot are identical in both folders.

### 0. Coupon (15 min) - print it now, test it later
- File: `cad/out/standard-headers/coupon.stl`. Lay it flat side down. No supports.
- **Check 1 needs one MX switch** (Stage 2). Push it into the 13.9, 14.0 and 14.1 holes. The right hole **clicks in and holds**.
- **Check 2 needs M2 heat-set inserts** (Stage 4). Heat-set one insert into each boss: 2.8, 3.0 and 3.2. The right one goes
  in straight, sits flush, and does not spin when you drive a screw in.
- If the best switch hole is not 14.0, or the best boss is not 3.0, the owner changes `cad/src/params.py`, runs
  `sh cad/run_all.sh` again, and sends new files. **Do not print the case before both checks are done.**

### 1. Parts (all from the folder named above)

| File | Qty | Colour | On the bed | Supports |
|---|---|---|---|---|
| `tray-L.stl`, `tray-R.stl` (the **tub**: floor + low wall) | 1 each | opaque: black, or **white/grey for a brighter glow** | as exported: **floor down** | none |
| `ring-L.stl`, `ring-R.stl` (the **light ring**, new in Rev C) | 1 each | **clear / translucent PETG** (or translucent PLA) | as exported: flat bottom down | none |
| `frame-L.stl`, `frame-R.stl` | 1 each | opaque black | as exported: **flat underside down**, OLED tower up | none (the tower roof is a ~20 mm bridge) |
| `plate-L.stl`, `plate-R.stl` | 1 each, only until a laser-cut plate exists (or keep them) | any | flat | none |
| `tent-foot.stl` | 0-4, optional | any | small plug pointing **up** | none |

The ring is a 7.6 mm tall band that sits between the tub and the frame. The 10 case screws pass through tub and ring.
Each half is about **149 x 107 mm**; it fits a 180 x 180 mm bed.

### 2. Settings

| Setting | Value |
|---|---|
| Material | **PETG** (preferred). PLA+ is OK indoors. |
| Nozzle / layer | 0.4 mm / **0.2 mm** (0.16 mm for the frame if you like) |
| Walls / perimeters | **4** (needed around the insert holes) |
| Top / bottom layers | 5 / 5 |
| Infill | 25 % gyroid; 40 % on the tub for more weight. **Ring: 100 %** (lines), so it glows evenly instead of showing the infill pattern. |
| Brim | 5 mm on tubs and frames (the ring usually needs none) |
| Bridges | 20-25 mm/s, fan 100 % (tower roof, switch pocket, tab pockets) |

### 3. Heat-set inserts (frame only, 10 per frame, 20 total)
1. Insert: M2 brass, OD 3.2 mm, length 3-4 mm. This matches the 3.0 mm hole; use the hole size the coupon chose.
2. Put the frame upside down, so the holes face up.
3. Iron at 220-230 °C for PETG (200-210 °C for PLA).
4. Let the insert sink in under light pressure. Stop when it is flush, then press it flat with a cold steel ruler for 5 s.
5. What you should see: the inserts are flush and straight, with no bulge on the outside wall.

### 4. Hardware for the owner (not printed)
- **10 x M2 x 12 mm socket-head or pan-head screws per half** (same as Rev B.1: the counterbores are deeper in Rev C).
  1.5 mm hex key (socket head) or #1 Phillips (pan head). Not countersunk, no other length.
- Gasket strips: 1.5 mm PORON, silicone or EVA, 3 x 12 mm, 16 per half. Rubber feet: 10 mm, 5 per half.
- Laser shop: see `cad/out/LASER-CARD.md`.

### 5. If something goes wrong
- **Corners lift**: use a brim or glue stick.
- **The tower roof sags**: slow the bridges down and turn the fan up.
- **An insert is crooked**: reheat it, pull it out, let the plastic cool, then retry.
- **The ring looks stripy**: print it with 100 % infill, or sand the outside lightly (a frosted ring glows more evenly).
