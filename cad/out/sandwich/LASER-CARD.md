# Laser-cut card - Eclipse 42 keyboard (for the acrylic / laser shop)

Show this page to the shop, with the DXF files on a pen drive. Nothing here has been cut before.

**For every file: units are millimetres, cut at 1:1 (100 %). Do not scale, do not mirror.**
Cut the `CUT_INNER` layer (holes) first, then `CUT_OUTER` (the outline). The L and R files are already mirror images
of each other: cut each file exactly once. Please leave the protective film on while cutting (less scorching).

## Option A - sandwich build (the first build)

| File (folder `cad/out/sandwich/`) | Material | Qty | Size (about) | Check after cutting |
|---|---|---|---|---|
| `bottom-plate-L.dxf`, `bottom-plate-R.dxf` | **3 mm CLEAR cast acrylic** | 1 each | 133.7 x 91.4 mm | 9 round holes of 2.4 mm each |
| `oled-cover-L.dxf`, `oled-cover-R.dxf` | **2 mm smoked (or clear) acrylic** | 1 each | 20.2 x 59.8 mm | 2 holes of 2.4 mm + 1 hole of 2.2 mm |
| *optional:* `switch-plate-L.dxf`, `switch-plate-R.dxf` | **1.5 mm aluminium or FR4 only** (not acrylic: it cracks when switches are pulled; most CO2 lasers can't cut polycarbonate or metal) | 1 each | 132.9 x 91.4 mm | 21 square holes of exactly 14.0 mm + 5 round 2.4 mm holes |

The switch plate is better ordered as FR4 from JLCPCB with the PCBs (`plates-top-gerber.zip`, see the guide, chapter 6).
Skip that row at the laser shop if you do.

## Option B - Rev C case

| File (folder `cad/out/standard-headers/`, or the folder on the print card) | Material | Qty | Check |
|---|---|---|---|
| `oled-cover-L.dxf`, `oled-cover-R.dxf` | 1.5 mm smoked acrylic | 1 each | 15 x 42 mm, no holes |
| *optional:* `plate-L.dxf`, `plate-R.dxf` | 1.5 mm polycarbonate, FR4 or aluminium | 1 each | 21 square holes of 14.0 mm, 8 tabs on the edge |

## What you should see
- Measure one hole with a ruler or calipers: 2.4 mm round holes, 14.0 mm square holes (switch plate).
- Lay the bottom plate on the paper template `cad/out/sandwich/bottom-plate-L.svg` printed at 100 %: the outline and holes line up.
- Edges are clean and clear (not frosted or melted).

Rough price: ₹300-800 for the whole job (estimate, not quoted).
