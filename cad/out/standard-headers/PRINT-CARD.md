# Print card - Eclipse 42 keyboard case (2 halves)

Thank you for printing this! The design has not been printed before, so please **print the coupon first**.

## Which folder?
The owner fills this in after measuring (see `cad/README.md`, "Which folder do I print?"):

**Tray and frame from folder: `cad/out/________________________/`**

- The default is `cad/out/standard-headers/` (**recommended**).
- Use `cad/out/lowprofile/` only if the owner bought Mill-Max low-profile sockets.
- The coupon, plate and tent foot are identical in both folders.

## 0. Coupon (15 min) - print it now, test it later
- File: `cad/out/standard-headers/coupon.stl`. Lay it flat side down. No supports.
- **Check 1 needs one MX switch.** The switches arrive in Stage 2. Push the switch into the 13.9, 14.0 and 14.1 holes.
  The right hole **clicks in and holds**.
- **Check 2 needs M2 heat-set inserts.** These arrive in Stage 4; a small 10-pack can be bought early. Heat-set one insert into
  each boss: 2.8, 3.0 and 3.2. The right one goes in straight, sits flush, and does not spin when you drive a screw in.
- If the best switch hole is not 14.0, or the best boss is not 3.0, the owner changes `cad/src/params.py`, runs
  `sh cad/run_all.sh` again, and sends you new files. **Do not print the case before both checks are done.**

## 1. Parts list (all from the folder named above)

| File | Qty | Orientation on the bed | Supports |
|---|---|---|---|
| `tray-L.stl`, `tray-R.stl` | 1 each | as exported: **floor down** | none |
| `frame-L.stl`, `frame-R.stl` | 1 each | as exported: **flat underside down**, OLED tower up | none (the tower roof is a ~20 mm bridge) |
| `plate-L.stl`, `plate-R.stl` | 1 each, only until the polycarbonate plates are cut | flat | none |
| `tent-foot.stl` | 0-4, optional | small plug pointing **up** | none |

Each half is about **149 x 107 mm**. It fits a 180 x 180 mm bed.

## 2. Settings

| Setting | Value |
|---|---|
| Material | **PETG** (preferred). PLA+ is OK indoors. Matte black. |
| Nozzle / layer | 0.4 mm / **0.2 mm** (0.16 mm for the frame if you like) |
| Walls / perimeters | **4** (needed around the insert holes) |
| Top / bottom layers | 5 / 5 |
| Infill | 25 % gyroid. Use 40 % on the tray for more weight. |
| Brim | 5 mm on trays and frames |
| Bridges | 20-25 mm/s, fan 100 % (for the tower roof, the switch pocket and the tab pockets) |

## 3. Heat-set inserts (frame only, 10 per frame, 20 total)
1. Insert: M2 brass, OD 3.2 mm, length 3-4 mm. This matches the 3.0 mm hole; use the hole size the coupon chose.
2. Put the frame upside down, so the holes face up.
3. Iron at 220-230 °C for PETG (200-210 °C for PLA).
4. Let the insert sink in under light pressure. Stop when it is flush, then press it flat with a cold steel ruler for 5 s.
5. What you should see: the inserts are flush and straight, with no bulge on the outside wall.

## 4. Hardware for the owner (not printed)
- **10 x M2 x 12 mm socket-head or pan-head screws per half.** Use a 1.5 mm hex key for socket heads or a #1 Phillips for pan heads.
  Do not use countersunk screws, and do not use other lengths.
- Gasket strips: 1.5 mm PORON, silicone or EVA, 3 x 12 mm, 16 per half.
- Rubber feet: 10 mm, 5 per half.
- Laser shop: `plate-L.dxf` and `plate-R.dxf` in 1.5 mm polycarbonate; `oled-cover-L.dxf` and `oled-cover-R.dxf` in 1.5 mm smoked acrylic.
  The files are in mm at 1:1.

## 5. If something goes wrong
- **Corners lift**: use a brim or glue stick.
- **The tower roof sags**: slow the bridges down and turn the fan up.
- **An insert is crooked**: reheat it, pull it out, let the plastic cool, then retry.
