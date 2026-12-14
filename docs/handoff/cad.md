# CAD handoff - Eclipse 42 Rev B

> **Superseded in part by CAD Rev C** (battery revision for the RGB build): see `docs/handoff/case-revC.md`.
> Rev C changes: 603048 cell (pocket 31.5 x 52.5 x 1.4 mm under column 4), everything +2.0 mm taller (rim 19.9, tower 29.9 / 25.9),
> tray split into `tray` (tub) + `ring` (translucent), PCB hole fixes ((18.42, 44.51); wire hole is 2.2 mm), 78 checks per variant,
> and the new option A sandwich build in `cad/out/sandwich/`. Numbers below are Rev B / B.1 where they differ.

## Rev B.1 changes (after review; supersedes the numbers below where they differ)

**Folders.** The flat `cad/out/*.stl` set and `cad/out/variant-std-headers/` are gone. Every print file now lives in a variant folder;
the file names inside are unchanged (`tray-L.stl` etc.).
- `cad/out/standard-headers/` is **RECOMMENDED / default**. Use it with standard 2.54 mm female headers.
- `cad/out/lowprofile/` is for Mill-Max 315 low-profile sockets.
- The top of `cad/out/` holds copies of the standard-headers `geometry.json`, `assembly.glb`, `assembly.json` (paths now
  `standard-headers/...`), `assembly/`, `fit-L/R.svg`, `drawings/`, `verify-report.json`, plus `PRINT-CARD.md`.
  There are no top-level print files any more.
- **Guide/BOM: update these paths.** Old `cad/out/tray-L.stl`, `coupon.stl` and `plate-L.dxf` become `cad/out/standard-headers/<same name>`.

**OLED header stack (P0-1).** There is a new parameter `OLED_BOTTOM_ABOVE_PCB` (env `ECLIPSE_OLED_H`). The OLED is no longer
placed relative to the controller.

| | standard-headers | lowprofile |
|---|---|---|
| controller underside above PCB top (X) | 8.5 (was 8.5 in the old variant) | 4.0 (unchanged) |
| OLED module underside above PCB top (Y) | **11.0** (8.5 female + 2.5 male-header plastic; was 10.7) | **7.0** (low-profile socket + 2.5 plastic; was 6.2) |
| OLED glass top z / tower roof underside z | 23.7 / 25.2 (air **1.5**, was 0.3) | 19.7 / 21.2 (air **1.5**, was 0.6) |
| acrylic z | 26.4-27.9 | 22.4-23.9 |
| **tower top (case max height)** | **27.9** (was 26.7) | **23.9** (was 22.2) |
| USB-C slot centre z (14 x 10 slot unchanged) | 16.77 | 12.27 |
| controller top (+0.8 stubs) to OLED underside | 0.1 mm spare: clip stubs flush | 0.6 mm spare |

- `OLED_AIR` went from 0.6 to 1.5. If the module sits up to 0.5 mm higher than planned, it still has 1.0 mm.
  Verify also checks that a module raised 1.0 mm does not collide.
- The OLED window (8.5 x 26) is centred on the estimated active area: 1.45 mm margin, checked.
- **Measurement table** (also in `cad/README.md`):

  | Measured | Folder |
  |---|---|
  | X 7.0-8.7 **and** Y 10.0-11.5 **and** Y - X >= 2.5 | `standard-headers` |
  | X 3.4-5.5 **and** Y 6.0-7.5 **and** Y - X >= 2.5 | `lowprofile` |
  | otherwise | `ECLIPSE_CTRL_SOCKET_H=X ECLIPSE_OLED_H=Y sh cad/run_all.sh` writes `cad/out/custom-ctrlX-oledY/` |

  X below 3.4 is never OK, because the USB-C hits the PCB.

**Battery (P2-12 / beginner P0).**
- Pocket depth 1.2 → **1.4** (1.0 mm of floor left under the cell). Pocket floor z 1.2 → **1.0**.
- Design cell thickness 5.0 → **4.5 max measured** (incl. protection PCB + tape). Guaranteed air 0.3 → **1.0 mm**.
- **Recommended cell: 4.0 mm (402030 / 403035 / 403040 class), which gets 1.5 mm of air.** 5 mm cells (502030/503040) are no longer recommended.
- Pocket plan size is unchanged: 36 x 46, max cell 34 x 44 mm. Socket bottoms (6.5) and PCB z are unchanged.
- **Kapton note:** put one layer of Kapton tape on the cell's top face and over the PCB joints above the pocket. After assembly,
  press the keys above the battery; you should feel no hard contact.
- The demo battery placeholder is now 4 x 30 x 40.

**Battery wire route (P1-3).**
- B+ (switch COM) and B- drop through the **unused Corne M2 hole at (116.68, 54.49)** (4.3 mm). It sits in the open tower void below the controller, not under the plate.
- From there, two **3.0 x 1.0 mm floor grooves** run to the battery pocket (end at 79.0, 50.5) and to the power-switch pocket (ends at 101.98, 4.25).
  1.4 mm of floor remains under them.
- Use 26-28 AWG silicone wire: about 6 cm from B+ to the switch, about 10 cm for the battery leads.
- The route is in `geometry.json` under `wire_route_left`, and it is checked against the screw bosses and feet.

**Rebuild route (P1-9 / beginner P1-3).**
- `sh cad/run_all.sh` now bootstraps from a fresh clone. If missing, it clones crkbd `v3-final`. If the venv is missing,
  it uses `uv` to fetch Python 3.12 and install the pinned `cad/requirements.txt` into `cad/.venv` (~1.4 GB, 2-5 min).
- It then builds both variants (~70 s). The only prerequisite is `brew install uv`.
- I verified that the requirements resolve and the script parses. I did **not** test a full re-install from zero.

**PRINT-CARD.** It now names full folder paths and has a "fill in the folder" blank. It says Check 1 needs a switch
(Stage 2) and Check 2 needs inserts (Stage 4), and not to print the case before both checks. The hex key is now 1.5 mm
(socket head) or #1 Phillips (pan head). There is a copy in each variant folder.

**Verify:** 62 checks per variant, **62/62 pass in both**. The 9 new checks cover OLED air, controller-to-OLED spare, OLED
footprint in the tower, window vs active area, OLED raised 1 mm, 4.0 and 4.5 mm cell air, the wire hole and the grooves.
Previews, drawings (now labelled with the variant) and fit templates are regenerated.

**Unchanged:** case 148.75 x 106.9 mm, walls, screws (10 x M2 x 12, positions), inserts (3.0 mm), plate/DXF, USB slot size,
switch pocket, gaskets, feet.

---

Owner: CAD agent. Everything is in `cad/`. To regenerate: `sh cad/run_all.sh` (about 40 s). Details are in `cad/README.md`.
**Nothing has been printed, laser-cut or test-fitted.** "Verified" below means checked against the CAD model only.

## Source geometry
- I used **foostan/crkbd tag `v3-final`, commit `fbb146fe372ce8b2b1543ced67367bf19e910945`**, file
  `corne-cherry/pcb/corne-cherry.kicad_pcb` (title block "Corne Cherry", rev **3.0.1**, 2020-09-28). The clone is in `cad/vendor/crkbd-v3/`.
- crkbd `main` is now **v4.1**, with an RP2040 on board and no Pro Micro footprint. It is NOT the board in the SPEC. Anyone who
  links "crkbd" in the guide must link the `v3-final` tag (or the `corne-cherry-v3.0.1` tag).
- I parsed the real file; no fallback was needed. It is a **panel**: both halves plus a breakaway frame. From Edge.Cuts the
  panel is about **275.5 x 105.6 mm**, and each half board is **133.75 x 91.9 mm**. **Sourcing/guide:** the JLCPCB price
  depends on which file is ordered. Ordering the panel means 1 panel = 1 left + 1 right; the panel is not 135 x 95. Please re-check the quote.
- Key pitch in this PCB is **19.00 mm** in x and y, not 19.05. The thumb keys are 1u at 0 deg, 1u at 15 deg clockwise, and **1.5u**
  on the inner thumb, which stands about 30 deg off vertical (`rot = -60` with w=1.5). So you need 2 x 1.5u caps (SPACE, ENTER), as the SPEC says.
- Controller footprint U1 `ProMicro_v3`. It mounts on the **top side, components facing the PCB** (crkbd v3 build guide).
  USB end points to the rear (top edge). The USB-C tip is flush with the PCB edge (y = 7.05 vs edge 7.00).
- OLED header J2 is 4 pins along x at y = 47.26. The module (38 x 12, EST) lies along y over the controller.
- Reset switch RSW1 is at (131.24, 46.76). **TRRS jack J1** footprint is at (126.9, 54.5). It is **not fitted** on the wireless
  build, and the case wall there is closed.
- The Corne M2 holes (7 per half, listed in `geometry.json`) are **not used**. This is a gasket mount, so the PCB floats on the switches.

## Files produced (all exist)
- `cad/out/geometry.json`: the contract, plus extras: `keys_right`, `plate_outline_left`, `usb_slot_left`, `gasket_tabs_left`,
  `feet_left`, `oled_tower_left`, `reset_left`, `trrs_left`, `demo_layout`.
- Print/CAD files: `tray-L/R`, `frame-L/R`, `plate-L/R`, `oled-cover-L/R`, `coupon`, `tent-foot` (`.step` + `.stl` each).
- Laser files: `plate-L/R.dxf` (layers CUT_OUTER / CUT_INNER), `oled-cover-L/R.dxf`.
- Demo: `assembly.glb` (glTF Y-up, **mm**, 118 named nodes), `assembly.json` (file, kind, colour, opacity, material, position),
  `assembly/*.stl`, `assembly-combined.stl`.
- Paper: `fit-L.svg`, `fit-R.svg` (A4 1:1, 50 mm bar). Drawings: `drawings/top-L.svg` (A3 1.5:1),
  `drawings/sections.svg` (true mesh sections, 2:1, z-stack), `drawings/bottom-L.svg`.
- `previews/*.png`, `verify-report.json`, `PRINT-CARD.md`, `cad/README.md`.
- `out/standard-headers/` (B.1): tray/frame/cover rebuilt for standard 8.5 mm female headers (see open issue 1).

## Key numbers (left half; right = mirror)
- **Case per half: 148.75 x 106.9 mm.** Height: 17.9 mm at the rim. At the tower: **27.9 mm** (standard-headers) or 23.9 mm (lowprofile). Add about 2 mm for the feet.
- The outline hugs the PCB. Walls are 6.5 mm (inner face 1.0 mm off the PCB edge). Outside corners are rounded r = 7.5 and
  inside corners r = 3. It keeps the stepped columns and the thumb fan.
- **z-stack (z = 0 is under the tray floor; lowprofile values, see the B.1 table for the standard set):** floor top 2.4 | battery pocket floor 1.0 | socket bottoms 6.5 |
  PCB 8.3-9.9 | tray/frame split 12.4 | plate 13.4-14.9 (MX standard: 5.0 above PCB top) | case rim 17.9 |
  controller 13.9-15.5 (EST) | USB-C centre 12.27 (EST) | OLED 16.9-19.7 (EST) | tower roof underside 21.2 |
  acrylic 22.4-23.9 (flush).
- **USB slot:** 14 x 10 mm, rounded, at x = 123.62, centre z = 12.27. A 12 x 7 overmould clears it with 1.0 mm at the sides and
  1.5 mm above and below. It still clears if the controller sits up to +/-1.5 mm off the estimate.
- **Battery pocket (B.1):** 36 x 46 x 1.4 mm deep, centre (62.0, 36.5), under columns 2-4. **Max cell 34 x 44 x 4.5 mm measured.**
  Recommended cell: 4.0 mm (403040 class), which gets 1.5 mm of air. Add Kapton tape.
- **Power switch:** pocket 13 x 4.6 x 5.5 mm in the rear wall above T, centre x = 101.98, z = 2.4-7.9. Lever slot is 7 x 3 mm.
  It fits the Robocraze 12 x 4 mm SPDT or an SS12D00 (EST). The battery + lead goes to the switch, then to B+.
- **Screws: 10 per half, M2 x 12 socket- or pan-head (NOT countersunk), from below**, into M2 heat-set inserts in the frame.
  Positions (x, y): (-4.25, 53.13) (-4.25, 14.88) (5.70, 2.75) (47.50, -2.00) (84.50, -2.00)
  (138.00, 14.26) (138.00, 40.25) (125.45, 90.36) (97.81, 86.33) (11.15, 67.51).
  Engagement is 3.1 mm. A 10 mm screw is too short and a 14 mm screw bottoms out. **BOM: change M2x6/8 CSK to M2x12 SHCS/pan.**
- **Inserts:** the hole is 3.0 mm, 4.5 mm deep, sized for the OD 3.2 mm, L 3-4 inserts Robu stocks. The coupon tests 2.8, 3.0 and 3.2.
  Use 3.2 for OD 3.5-3.6 inserts. 20 inserts total.
- **Gaskets:** 8 tabs per half, 12 mm wide, 3.5 mm out. Each tab gets 1.5 mm PORON/silicone strips above and below,
  compressed to 1.0. That is 16 strips (about 3 x 12 mm) per half.
- **Feet:** 5 recesses per half, 10.5 mm wide x 1.0 mm deep, for 10 mm bumpons (10 total). Optional `tent-foot` x2 per half gives about 4 deg.
- **Plate:** 1.5 mm, 21 x 14.0 mm square holes per half. The plate stops at column 5; the controller column is the OLED tower.
- **OLED window:** 8.5 x 26 mm through the roof. Acrylic is 15 x 42 x 1.5 mm. The reset pin hole is 2.2 mm (paperclip).
- **Mirror:** right = mirror across x = 137.180 in geometry frame (KiCad panel spacing). The demo uses x = 161.251 (40 mm gap).
  Not mirrored: only the engraved L / R letter under each tray. The controller is mounted the same way on both halves.

## Verified (CAD model only, `verify-report.json`: 62/62 pass in each variant (B.1))
- All 10 STL are watertight volumes. All STEP files are valid single solids.
- The DXF switch holes read back at the switch centres (error 0.0000 mm) and measure 14.000 mm. The plate web is at least 2.39 mm.
- No keycap overlaps (18 mm / 27.5 mm caps). The closest pair is 0.98 mm apart. Caps sit at least 0.89 mm inside the frame.
  Caps pressed 4 mm down do not hit the frame or tower.
- There are no collisions between the case and the placeholder controller, USB-C, OLED, headers, PCB, switches, sockets, battery or switch.
  The power-switch placeholder overlaps 0.19 mm3, which is negligible placeholder slop.
- The USB path is clear, as above. The battery clears the sockets. Insert walls are at least 1.75 mm. The screw counterbore skin is at least 0.6 mm.
- Preview renders were inspected by eye. The case reads as a Corne case (stepped top, thumb fan, OLED tower), not a slab.

## Unverified / estimates
- **Controller socket height (4.0 mm, PCB top to controller underside), OLED module thickness 2.8, OLED gap 0.6:** all EST.
  These set the USB slot height and the tower height.
- OLED module size 38 x 12 and active-area position: typical values, not measured.
- Slide-switch body size, the overmould size of the user's cable, real DSA cap size (18.0-18.2), and printer tolerances.
- Hot-swap socket protrusion of 1.8 mm is from the commonly quoted Kailh figure. Not measured.

## Open issues
1. **Controller height decides two features.** Sourcing found only standard-height round female headers locally. With those, use
   `out/standard-headers/` (B.1) (controller underside at PCB + 8.5, USB centre z = 16.77, tower 26.7 mm). With Mill-Max
   low-profile sockets, use the main set. **The guide must make the reader measure "PCB top to controller underside" before printing.**
2. **The USB-C receptacle hangs under the controller** because the components face the PCB. With low-profile sockets, PCB to
   controller underside must be **at least 3.4 mm**, or the receptacle hits the Corne PCB. A fat cable overmould can also touch
   the PCB edge, because the receptacle is flush with it. Recommend a slim-overmould USB-C cable.
3. The reset button is reachable only through the 2.2 mm hole (paperclip). Firmware should keep a `&bootloader` / `&sys_reset` key.
4. Gasket material (PORON) and rubber feet are not found at the Indian shops sourcing checked. Silicone strip, EVA foam tape
   or neoprene 1.5 mm are fine substitutes. The geometry assumes 1.0 mm compressed thickness.
5. The frame's tower roof prints as a ~20 mm bridge. It is fine on most printers; the PRINT-CARD covers the sag fix.
6. There is no bottom case foam part. If wanted, cut 3 mm foam to `case_outline` minus the battery pocket. The PCB-to-floor gap is 5.9 mm.
