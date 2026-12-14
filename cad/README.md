# Eclipse 42 - case CAD (Rev C)

**Rev C (battery revision).** The case now takes a 6 mm **603048** LiPo (~900 mAh; max 31 x 52 x 6.5 mm measured) so the
RGB lights last a working day. There are two builds:
- **Option A - sandwich (recommended first):** `cad/out/sandwich/` - official Corne plate outlines (MIT, see
  `cad/out/sandwich/LICENSE-crkbd.txt`), 3 mm clear acrylic bottom plate, M2 x 15 standoffs, battery on the plate. See "Option A" below.
- **Option B - Rev C printed case:** `cad/out/standard-headers/` (recommended) and `cad/out/lowprofile/`. Same style as Rev B.1,
  2.0 mm taller, battery pocket under column 4, tray split into an opaque tub + a translucent light ring.
Render-agent handoff: `docs/handoff/case-revC.md`.

This folder holds a gasket-mount case for the **Corne Cherry v3.0.1** PCB (foostan/crkbd, tag `v3-final`,
commit `fbb146fe37`). Everything is generated from Python. **Nothing here has been printed or test-fitted yet.**

## What the case is

Each half of the Rev C case (option B) has 5 parts:

| Part | Made by | What it does |
|---|---|---|
| `tray-L/R` | 3D print, opaque | The bottom **tub** (z 0-6.8). Battery pocket 31.5 x 52.5 x 1.4 mm under column 4, the power-switch pocket, wire grooves, screw counterbores (5.5 mm deep) and rubber-feet recesses. |
| `ring-L/R` | 3D print, **clear/translucent PETG**, 100 % infill | The **light ring** (z 6.8-14.4): the upper part of the tray wall, lit by the 6 underglow LEDs. The power-switch lever slot stays in the tub. The 10 screws pass through it. |
| `frame-L/R` | 3D print | The top bezel. It clamps the plate tabs, carries the raised **OLED tower** over the controller, the acrylic window recess and the reset pin hole. M2 heat-set inserts go in from below. |
| `plate-L/R` | laser-cut 1.5 mm polycarbonate (DXF), or print the STL in PETG as a prototype | The switch plate. It has 14.0 mm holes and 8 **gasket tabs** that sit between two foam/silicone strips. |
| `oled-cover-L/R` | laser-cut 1.5 mm smoked acrylic (DXF) | The OLED window, 15 x 42 mm. It sits flush in the tower recess. |

How it goes together: the switches clip into the plate. The PCB hangs from the switches; it does not touch the
case, which is what "gasket mount" means. The plate tabs are squeezed between gasket strips on the ring rim and under the
frame. Ten M2 x 12 socket- or pan-head screws per half (1.5 mm hex key / #1 Phillips; not countersunk) go in from the bottom, through the tub and ring wall, into inserts in the frame.
The Corne's own M2 holes are **not used**: screwing the PCB down would stop it floating.

## Which folder do I print? (measure first)

The case comes in two **header-stack variants**. They differ only in the tray and frame (USB slot height, OLED tower height).
Fit the sockets first, then measure from the **top surface of the Corne PCB**:
- **X** = gap to the **underside of the controller board**, with the controller pushed fully into its sockets.
- **Y** = gap to the **underside of the OLED module PCB**, with the module and its pins pushed into the 4-pin socket.

| You measured | Folder | Tower height |
|---|---|---|
| X = 7.0-8.7 mm **and** Y = 10.0-11.5 mm **and** Y - X >= 2.5 mm (standard 8.5 mm female headers; OLED on its male header) | `cad/out/standard-headers/` (**RECOMMENDED**: only these headers were found locally) | 29.9 mm |
| X = 3.4-5.5 mm **and** Y = 6.0-7.5 mm **and** Y - X >= 2.5 mm (Mill-Max 315 low-profile sockets for both) | `cad/out/lowprofile/` | 25.9 mm |
| anything else | rebuild with your numbers (below) | - |

What the limits mean:
- The USB slot tolerates a controller height error of +/-1.5 mm.
- The tower leaves 1.5 mm of air over the OLED glass, so the module may sit up to 0.5 mm higher and still clear by 1.0 mm.
- Y - X >= 2.5 leaves room for the controller board (1.6 mm) plus clipped pin stubs and the B+/B- joints.
- X below 3.4 is not allowed: the USB-C receptacle hangs under the controller and would hit the PCB.

Custom rebuild (from the kit root, about 40 s once the toolchain is installed):

```sh
ECLIPSE_CTRL_SOCKET_H=7.2 ECLIPSE_OLED_H=10.6 sh cad/run_all.sh
# -> cad/out/custom-ctrl7.2-oled10.6/   (same file names inside)
```

## Files

Each variant folder (`cad/out/standard-headers/`, `cad/out/lowprofile/`) is complete. The file names are the same in both.

| File | What it is |
|---|---|
| `tray-L/R.step/.stl`, `ring-L/R.step/.stl`, `frame-L/R.step/.stl` | The printed case. **These differ between the variants.** |
| `plate-L/R.step/.stl/.dxf` | The plate. It is the same in both variants. DXF layers: `CUT_OUTER` (outline), `CUT_INNER` (switch holes), units mm, 1:1. |
| `oled-cover-L/R.step/.stl/.dxf` | The 15 x 42 x 1.5 mm smoked acrylic window. |
| `coupon.step/.stl` | Test print: 13.9/14.0/14.1 switch holes, plus 2.8/3.0/3.2 insert bosses. |
| `tent-foot.step/.stl` | Optional tenting foot. |
| `geometry.json` | The geometry contract for this variant (`variant`, `header_stack`, z-stack, `wire_route_left` ...). |
| `assembly.glb`, `assembly.json`, `assembly/*.stl`, `assembly-combined.stl` | The demo assembly. GLB is Y-up, in mm, with named nodes; the JSON lists file, colour, material and position for each. |
| `fit-L.svg`, `fit-R.svg` | 1:1 A4 paper templates with a 50 mm scale bar. |
| `drawings/top-L.svg`, `drawings/sections.svg`, `drawings/bottom-L.svg` | Dimensioned top view, true mesh sections with the z-stack, and bottom view. |
| `previews/*.png` | Quick renders. |
| `verify-report.json` | 78 automatic geometric checks (all pass in both variants), including battery-pocket clearance for the largest cell and underglow LEDs not blocked. |
| `PRINT-CARD.md`, `LASER-CARD.md` | One page for the person printing, one for the laser shop (both options). |

Top-level `cad/out/` holds **copies of the recommended (standard-headers) variant**: `geometry.json`, `assembly.glb`,
`assembly.json` (its paths point into `standard-headers/`), `assembly/`, `fit-L/R.svg`, `drawings/` and `verify-report.json`.
It also holds `PRINT-CARD.md` and `LASER-CARD.md`. There are no print files at the top level, so nobody prints the wrong set by accident.

## Battery and wires
- **Cell:** 6.0 mm thick, **603048** class (6 x 30 x 48 mm, ~900 mAh), protected, JST-PH 2.0. 603050 is fine if it measures within the limits.
  Maximum *measured* (with protection board and tape): option B 31 x 52 x 6.5 mm, option A 31 x 50 x 6.5 mm.
  A 6.0 mm cell gets 1.5 mm (B) / 1.6 mm (A) of air under the hot-swap sockets; a 6.5 mm cell 1.0 / 1.1 mm.
- **Why that size:** the 6 underglow LEDs (WS2812B, 5 x 5 x 1.6 mm, bottom side) sit in three columns (x = 27.9, 65.9, 103.9);
  the free strip between two columns is only 33.0 mm body-to-body. A 34 mm-wide 603450 would cover an LED. Option B puts the
  cell between LED columns 3 and 5 (under key column 4), option A between columns 1 and 3 (under key column 2).
- **Protect the cell:** Kapton on its top face and over the PCB joints above it; it must not touch an LED.
- **Wire route, option B:** only B+ (from switch pin 1) and B- go up, through the Corne's **2.2 mm** hole at (116.68, 54.49)
  (Rev B.1 wrongly said 4.3 mm), which opens into the space under the OLED tower. Below the PCB, 3 x 1 mm floor grooves lead to
  the battery pocket and the switch pocket. Use **28 AWG** silicone wire (two fit; 26 AWG does not).
- **Wire route, option A:** one **30 AWG** wire through each of the two 1.2 mm NPTH holes of the unused TRRS footprint J1,
  at (124.45, 54.52) and (131.45, 54.52). The slide switch sits in a printed holder on the bottom plate at the inner edge (y = 40).

## Option A - sandwich (`cad/out/sandwich/`, made by `src/sandwich.py`)

| File | Make | Notes |
|---|---|---|
| `bottom-plate-L/R.dxf/.stl/.step` | laser, **3 mm clear acrylic** | 133.7 x 91.4 mm, 9 x 2.4 mm holes (5 standoffs, 2 battery stops, 2 switch holder). `bottom-plate-L.svg` = 1:1 template. |
| `switch-plate-L/R.dxf/.stl/.step` | JLCPCB FR4 (`plates-top-gerber.zip`, preferred), laser alu/FR4, or PETG print | 21 x 14.0 mm cutouts, 5 x 2.4 mm holes. |
| `oled-cover-L/R.dxf/.stl/.step` | laser, 2 mm smoked acrylic | 20.2 x 59.8 mm; 2 x 2.4 mm + 2.2 mm reset-pin hole. |
| `battery-stop-rear/front-L/R.stl/.step` | print, clear PETG | 3 mm tall end stops, one M2 x 6 each (1.8 mm pilot). |
| `switch-holder-L/R.stl/.step` | print, clear PETG | Holds the SPDT switch at the inner edge, 2 x M2 x 6. |
| `assembly.glb/json`, `geometry-sandwich.json`, `verify-report.json` (54 checks), `previews/` | - | standard-headers stack. |

Hardware per half: 5 x M2 x 15 hex standoffs (**<= 3.5 mm across flats**, to pass the PCB's 4.3 mm holes) bottom plate -> switch plate;
2 x M2 x 15 (lowprofile: M2 x 12) standoffs PCB -> OLED cover; 9 x M2 x 5 (5 switch plate, 2 under the PCB into the cover standoffs,
2 cover top); 9 x M2 x 6 (5 bottom plate, 2 battery stops, 2 switch holder); 5 rubber feet >= 3 mm tall.
z-stack (z = 0 under the acrylic): plate 0-3, tape 3-3.5, cell 3.5-9.5 (max 10.0), socket bottoms 11.1, PCB 12.9-14.5,
switch plate 18.0-19.5, cover 29.5-31.5 (standard headers), keycap tops 33.1. The official plates fit the v3.0.1 PCB with
offset (-61.095, -61.106), worst residual 0.134 mm.

## How to regenerate (fresh clone)

```sh
brew install uv          # once, if you do not have it
sh cad/run_all.sh        # builds both Rev C variants, the sandwich and the top-level copies
```

`run_all.sh` does this:
1. It clones `foostan/crkbd` at tag `v3-final` into `cad/vendor/crkbd-v3` if that folder is missing.
2. It creates `cad/.venv` with **uv**, which downloads its own Python 3.12, then installs the pinned packages in
   `cad/requirements.txt`: cadquery + OCP (the OpenCascade kernel), trimesh, shapely, manifold3d, ezdxf, numpy, scipy,
   pillow, rtree and matplotlib. That is about 1.4 GB on disk and takes 2-5 minutes the first time. Nothing is installed outside `cad/`.
3. It runs `src/layout.py`, `build.py`, `assembly.py`, `drawings.py`, `render.py` and `verify.py` for each variant.
   This takes about 70 s for both on an Apple-silicon Mac.

All other parameters live in `src/params.py`: insert hole, cover thickness, wall, gasket and so on.

## Source code

| File | Job |
|---|---|
| `src/kicad_parse.py` | A tiny s-expression parser for `.kicad_pcb`. |
| `src/geometry.py` | Reads footprints and the Edge.Cuts outline, then converts to the contract frame (KiCad CCW angles become clockwise-positive). |
| `src/layout.py` | All plan-view features. Writes `geometry.json`. |
| `src/build.py` | CadQuery solids and STEP/STL/DXF export. |
| `src/assembly.py` | Placeholder parts, GLB, `assembly.json`. |
| `src/drawings.py` | SVG templates and drawings. |
| `src/render.py` | numpy z-buffer preview renderer. pyrender's GL path is unreliable on macOS. |
| `src/verify.py` | Geometric checks. |
| `src/sandwich.py` | Option A (sandwich) parts, its assembly, previews and its own checks. |
| `vendor/crkbd-v3/` | Shallow clone of foostan/crkbd at `v3-final`. Note: crkbd `main` is now v4.1 (RP2040 on board, no Pro Micro), so it is **not** used. |
