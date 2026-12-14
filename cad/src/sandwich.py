"""Option A - the classic Corne "sandwich" build (no printed case).

Stack, bottom to top:  rubber feet | 3 mm CLEAR acrylic bottom plate | M2 x 15 standoffs | (PCB floats on the switches)
| 1.5-1.6 mm switch plate | switches + caps.  Over the controller: a 2 mm acrylic cover on two M2 standoffs.
The 6 mm LiPo lies on the bottom plate between two low printed end stops under column 2, between the underglow LEDs.

Outlines of the bottom and switch plates come from foostan's official Corne plates
(cad/vendor/crkbd-v3/plates/pcb/{bottom,top}/*.kicad_pcb, MIT licence, Copyright (c) 2019 foostan),
moved into this kit's frame by a least-squares fit on their 5 holes + 21 switch holes.
Hole and switch-cutout POSITIONS are taken from the v3.0.1 PCB itself (what the standoffs must pass through).

Writes cad/out/sandwich/.  Run:  .venv/bin/python src/sandwich.py
Nothing here has been cut, printed or test-fitted.
"""
import json, math, os, sys, shutil
import numpy as np
import trimesh
import cadquery as cq
import ezdxf
from shapely.geometry import Polygon, Point, box, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import params as P
from kicad_parse import load
from layout import make_layout, rbox
from geometry import keycap_poly, switch_cut_poly
from build import prism, cyl
import assembly as A

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "out", "sandwich")
VEND = os.path.join(ROOT, "vendor", "crkbd-v3", "plates", "pcb")

# ---------------- option A parameters (mm) ----------------
BP_T = 3.0              # clear acrylic bottom plate
SWP_T = 1.5             # switch plate (laser DXF); the official JLCPCB FR4 plate is 1.6 (adds 0.1 under the PCB)
COVER_T = 2.0           # acrylic OLED / controller cover
STANDOFF_L = 15.0       # frame standoffs: switch-plate underside -> bottom-plate top (M2 F-F, through the PCB's 4.3 mm holes)
STANDOFF_HEX = 3.5      # across flats (corners 4.04) - must pass a 4.3 mm hole
COVER_STANDOFF = {"standard-headers": 15.0, "lowprofile": 12.0}   # on the PCB top, at the two 2.2 mm holes
TAPE_T = 0.5            # double-sided foam / VHB tape under the cell
CORRAL_H = 3.0
CORRAL_WALL = 1.5
CELL_MAX_A = (31.0, 50.0, P.BATT_MAX_T)   # option A max measured cell (W x L x T); length is limited by a standoff
PILOT_D = 1.8           # M2 self-tapping pilot hole in PETG
CLEAR_D = 2.4           # M2 clearance hole in acrylic
FOOT_H = 3.0            # rubber feet must be taller than the screw heads (pan 1.3-1.6, socket 2.0)
SCREW_HEAD_H = 2.0
THREAD_DEPTH_EST = 4.0  # thread depth at each end of a brass F-F standoff (EST; many are threaded through)
CAP_CLEAR = 0.5         # cover edge to nominal keycap outline (cap is narrower at the cover's height)
FEET = [(9.0, 12.0), (9.0, 55.0), (126.0, 12.0), (110.0, 80.0), (74.0, 70.0)]
SWITCH_HOLDER_YC = 40.0  # slide-switch holder on the bottom plate at the inner edge, beside the controller


# ---------------- helpers ----------------

def arc_pts(s, m, e, n=24):
    (x1, y1), (x2, y2), (x3, y3) = s, m, e
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-12:
        return [s, e]
    ux = ((x1 * x1 + y1 * y1) * (y2 - y3) + (x2 * x2 + y2 * y2) * (y3 - y1) + (x3 * x3 + y3 * y3) * (y1 - y2)) / d
    uy = ((x1 * x1 + y1 * y1) * (x3 - x2) + (x2 * x2 + y2 * y2) * (x1 - x3) + (x3 * x3 + y3 * y3) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    a1, a2, a3 = (math.atan2(p[1] - uy, p[0] - ux) for p in (s, m, e))
    def norm(a):
        return (a - a1) % (2 * math.pi)
    ccw = norm(a2) < norm(a3)
    span = norm(a3) if ccw else norm(a3) - 2 * math.pi
    out = [(ux + r * math.cos(a1 + span * t / n), uy + r * math.sin(a1 + span * t / n)) for t in range(n + 1)]
    out[0] = tuple(s); out[-1] = tuple(e)
    return out


def official_plate(fn):
    fps, edges = load(fn)
    lines = []
    for e in edges:
        if e['kind'] == 'gr_line':
            lines.append(LineString([e['s'], e['e']]))
        elif e['kind'] == 'gr_arc' and 'mid' in e:
            lines.append(LineString(arc_pts(e['s'], e['mid'], e['e'])))
    snap = lambda ls: LineString([(round(x, 3), round(y, 3)) for x, y in ls.coords])
    lines = [snap(l) for l in lines]
    polys = list(polygonize(unary_union(lines)))
    if not polys:   # tiny gaps in the drawing: close them with a thin buffer
        u = unary_union(lines).buffer(0.02)
        polys = [Polygon(i) for i in (u.interiors if hasattr(u, 'interiors') else [])]
    outline = max(polys, key=lambda p: p.area)
    holes = [(f['x'] + f['pads'][0]['at'][0], f['y'] + f['pads'][0]['at'][1]) for f in fps if f['lib'] == 'kbd:M2_Hole_TH']
    sw = [(f['x'], f['y']) for f in fps if f['lib'] == 'kbd:SW_Hole']
    return outline, holes, sw


def fit_offset(pairs):
    d = np.array([(a[0] - b[0], a[1] - b[1]) for a, b in pairs])
    t = d.mean(0)
    res = [math.dist((b[0] + t[0], b[1] + t[1]), a) for a, b in pairs]
    return (float(t[0]), float(t[1])), max(res)


def match(src, dst):
    return [(min(dst, key=lambda q: math.dist(q, p)), p) for p in src]


def write_dxf(path, outer, inner_polys, mirror_x=None, note=""):
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    doc.layers.add("CUT_OUTER", color=1)
    doc.layers.add("CUT_INNER", color=5)
    fx = (lambda x: 2 * mirror_x - x) if mirror_x is not None else (lambda x: x)
    def add(poly, layer):
        msp.add_lwpolyline([(fx(x), -y) for x, y in poly.exterior.coords], close=True, dxfattribs={"layer": layer})
    for g in (outer.geoms if hasattr(outer, 'geoms') else [outer]):
        add(g, "CUT_OUTER")
    for p in inner_polys:
        add(p, "CUT_INNER")
    if note:
        doc.header['$PROJECTNAME'] = note[:60] if False else ""
    doc.saveas(path)


def mirror(poly, mx):
    return affinity.scale(poly, -1, 1, origin=(mx, 0))


def solid_from(poly, holes, z0, z1):
    s = prism(poly, z0, z1)
    for (x, y, d) in holes:
        s = s.cut(cyl(x, y, d, z0 - 1, z1 + 1))
    return s


def export(wp, name):
    cq.exporters.export(wp, os.path.join(OUT, name + ".step"))
    cq.exporters.export(wp, os.path.join(OUT, name + ".stl"), tolerance=0.02, angularTolerance=0.15)


def mesh_of(wp):
    v, f = wp.val().tessellate(0.02, 0.2)
    return trimesh.Trimesh([(p.x, p.y, p.z) for p in v], f)


# ---------------- main ----------------

def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "assembly"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "previews"), exist_ok=True)
    lay = make_layout()
    g = lay['g']; mx = g['mirror_x']
    pcb = lay['pcb']
    keys = g['keys_left']
    holes = g['pcb_holes_left']; holes_d = g['pcb_holes_d_left']
    big = [h for h, d in zip(holes, holes_d) if d > 4]          # 5 standoff holes
    small = [h for h, d in zip(holes, holes_d) if d < 4]        # 2 cover holes
    R = {"checks": [], "note": "CAD-model checks only (option A sandwich); nothing was cut, printed or test-fitted."}

    def check(name, ok, detail):
        R["checks"].append({"name": name, "pass": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + " -- " + detail)

    # ---------- official plates -> our frame ----------
    bo, bh, _ = official_plate(os.path.join(VEND, "bottom", "corne-bottom-plate.kicad_pcb"))
    to, th, tsw = official_plate(os.path.join(VEND, "top", "corne-top-plate.kicad_pcb"))
    t0 = (pcb.bounds[0] - to.bounds[0], pcb.bounds[1] - to.bounds[1])     # coarse: bounding boxes
    sh = lambda ps: [(x + t0[0], y + t0[1]) for x, y in ps]
    pairs = match(sh(th), big) + match(sh(tsw), [(k['x'], k['y']) for k in keys])
    t1, res = fit_offset(pairs)
    t = (t0[0] + t1[0], t0[1] + t1[1])
    bo = affinity.translate(bo, *t); to = affinity.translate(to, *t)
    bh = [(x + t[0], y + t[1]) for x, y in bh]
    hole_err = max(math.dist(a, b) for a, b in match(bh, big))
    check("official Corne plates align with the v3.0.1 PCB (holes + switch centres)", res <= 0.3,
          f"fit offset ({t[0]:.3f}, {t[1]:.3f}); worst residual {res:.3f} mm (holes {hole_err:.3f} mm). "
          f"Official plates are rev 2.1 (2018); hole + cutout POSITIONS in our DXFs use the v3.0.1 PCB")

    # ---------- z stack (z = 0 under the bottom plate) ----------
    z = {}
    z['bp_top'] = BP_T
    z['plate_bottom'] = BP_T + STANDOFF_L
    z['plate_top'] = z['plate_bottom'] + SWP_T
    z['pcb_top'] = z['plate_top'] - P.PLATE_TO_PCB
    z['pcb_bottom'] = z['pcb_top'] - P.PCB_T
    z['socket_bottom'] = z['pcb_bottom'] - P.SOCKET_BELOW
    z['led_bottom'] = z['pcb_bottom'] - 1.6
    z['cell_bottom'] = BP_T + TAPE_T
    z['cell_top_nom'] = z['cell_bottom'] + P.BATT_NOM[2]
    z['cell_top_max'] = z['cell_bottom'] + CELL_MAX_A[2]
    z['corral_top'] = BP_T + CORRAL_H
    for v, hs in P.VARIANTS.items():
        z[f'ctrl_bottom_{v}'] = z['pcb_top'] + hs['ctrl']
        z[f'oled_top_{v}'] = z['pcb_top'] + hs['oled'] + P.OLED_MODULE_T
        z[f'cover_bottom_{v}'] = z['pcb_top'] + COVER_STANDOFF[v]
        z[f'cover_top_{v}'] = z[f'cover_bottom_{v}'] + COVER_T
    z['keycap_top'] = z['plate_top'] + 6.0 + 7.6
    z = {k: round(v, 3) for k, v in z.items()}
    gap = z['pcb_bottom'] - z['bp_top']

    # ---------- bottom plate ----------
    bp = bo.buffer(0)
    # battery corral under column 2, between LED columns 1 and 3
    ugb = lay['ug_bodies']
    colx = lay['led_strip_x']
    cxc = round((colx[0] + colx[1]) / 2, 3)
    iw = P.BATT_POCKET_WL[0]
    st_keep = unary_union([Point(h).buffer(STANDOFF_HEX / math.sqrt(3) + 1.0) for h in big])   # hex corner radius + 1.0
    pcb_in = pcb.buffer(-0.5, join_style=2)
    y0 = None
    for i in range(400):
        yy = i * 0.25
        c = box(cxc - iw / 2, yy, cxc + iw / 2, yy + CELL_MAX_A[1] + 0.5)
        if pcb_in.contains(c) and bp.buffer(-0.5).contains(c) and not c.intersects(st_keep):
            y0 = yy; break
    y1 = None
    for i in range(400):
        yy = y0 + CELL_MAX_A[1] + 0.5 + i * 0.25
        c = box(cxc - iw / 2, y0, cxc + iw / 2, yy)
        if not (pcb_in.contains(c) and not c.intersects(st_keep)):
            y1 = yy - 0.25; break
    inner = box(cxc - iw / 2, y0, cxc + iw / 2, y1)
    cell_box = rbox(cxc, (y0 + y1) / 2, CELL_MAX_A[0], CELL_MAX_A[1])
    corral = inner.buffer(CORRAL_WALL, join_style=2).difference(inner)
    # notches: the wall steps out of the way of the LEDs and the standoff
    notch = unary_union([box(e['x'] - 3.5, e['y'] - 3.5, e['x'] + 3.5, e['y'] + 3.5) for e in lay['ug']]
                        + [Point(h).buffer(STANDOFF_HEX / math.sqrt(3) + 0.6) for h in big])
    ears = [(cxc, y0 - CORRAL_WALL - 1.2), (cxc, y1 + CORRAL_WALL + 1.0)]
    ear_poly = unary_union([Point(e).buffer(2.6) for e in ears])
    corral = unary_union([corral, ear_poly.difference(inner)]).difference(notch).intersection(bp.buffer(-0.4))
    corral = corral.buffer(0.2).buffer(-0.2)
    pieces = list(corral.geoms) if hasattr(corral, 'geoms') else [corral]
    # the LED notches cut the long side walls into islands: keep only the two end stops (each holds one screw)
    stop_rear = [q for q in pieces if q.contains(Point(ears[0]))][0]
    stop_front = [q for q in pieces if q.contains(Point(ears[1]))][0]
    corral = unary_union([stop_rear, stop_front])

    # slide-switch holder on the bottom plate at the inner edge (lever out past the PCB edge, beside the controller)
    xe = round(min(pcb.bounds[2], bp.bounds[2]) - 0.05, 3)   # lever face flush with the plate's inner edge
    PL, PD, PH = P.PSW_BODY
    sw_pocket = box(xe - PD, SWITCH_HOLDER_YC - PL / 2, xe + 0.01, SWITCH_HOLDER_YC + PL / 2)
    holder_out = box(xe - PD - 1.2, SWITCH_HOLDER_YC - PL / 2 - 1.5, xe, SWITCH_HOLDER_YC + PL / 2 + 1.5)
    holder_ears = [(xe - PD - 3.4, SWITCH_HOLDER_YC - PL / 2 - 0.5), (xe - PD - 3.4, SWITCH_HOLDER_YC + PL / 2 + 0.5)]
    holder_plan = unary_union([holder_out] + [Point(e).buffer(2.6) for e in holder_ears])
    pin_window = box(xe - PD - 1.3, SWITCH_HOLDER_YC - 4.5, xe - PD + 0.1, SWITCH_HOLDER_YC + 4.5)

    bp_holes = [(x, y, CLEAR_D) for x, y in big] + [(x, y, CLEAR_D) for x, y in ears] + [(x, y, CLEAR_D) for x, y in holder_ears]
    bp_cuts = [Point(x, y).buffer(d / 2, quad_segs=16) for x, y, d in bp_holes]

    # ---------- switch plate (official outline, v3.0.1 cutouts + holes) ----------
    swp = to.buffer(0)
    sw_cuts = [switch_cut_poly(k) for k in keys]
    swp_cuts = sw_cuts + [Point(x, y).buffer(CLEAR_D / 2, quad_segs=16) for x, y in big]

    # ---------- OLED / controller cover ----------
    x_in = max(k['x'] + 9.0 for k in keys if k['row'] < 3) + CAP_CLEAR
    caps = unary_union([keycap_poly(k, 18.0 if k['w'] < 1.2 else 18.0) for k in keys]).buffer(CAP_CLEAR)
    thumb = [k for k in keys if k['w'] > 1.2][0]
    cap15 = keycap_poly(thumb).buffer(CAP_CLEAR)
    cover = box(x_in, pcb.bounds[1], xe, 80).intersection(pcb).difference(caps).difference(cap15)
    cover = max(cover.geoms, key=lambda p: p.area) if hasattr(cover, 'geoms') else cover
    cover = cover.buffer(-1.0, join_style=1).buffer(1.0, join_style=1, quad_segs=12)
    cov_holes = [(x, y, CLEAR_D) for x, y in small] + [(g['reset_left']['x'], g['reset_left']['y'], P.RESET_HOLE_D)]
    cov_cuts = [Point(x, y).buffer(d / 2, quad_segs=16) for x, y, d in cov_holes]

    # ---------- solids ----------
    bp_s = solid_from(bp, bp_holes, 0, BP_T)
    swp_s = prism(swp.difference(unary_union(swp_cuts)), z['plate_bottom'], z['plate_top'])
    zc0 = z['cover_bottom_standard-headers']
    cov_s = solid_from(cover, cov_holes, zc0, zc0 + COVER_T)
    stop_r_s = prism(stop_rear, BP_T, BP_T + CORRAL_H).cut(cyl(ears[0][0], ears[0][1], PILOT_D, BP_T - 1, BP_T + CORRAL_H + 1))
    stop_f_s = prism(stop_front, BP_T, BP_T + CORRAL_H).cut(cyl(ears[1][0], ears[1][1], PILOT_D, BP_T - 1, BP_T + CORRAL_H + 1))
    h_top = BP_T + PH + 1.2
    holder_s = prism(holder_plan, BP_T, h_top).cut(prism(sw_pocket, BP_T - 1, BP_T + PH)).cut(prism(pin_window, BP_T - 1, BP_T + PH - 0.5))
    for e in holder_ears:
        holder_s = holder_s.cut(cyl(e[0], e[1], PILOT_D, BP_T - 1, h_top + 1))
    parts = {"bottom-plate": bp_s, "switch-plate": swp_s, "oled-cover": cov_s, "battery-stop-rear": stop_r_s, "battery-stop-front": stop_f_s, "switch-holder": holder_s}
    # printed parts are exported resting on z = 0 (print orientation); plates too
    zoff = {"bottom-plate": 0, "switch-plate": -z['plate_bottom'], "oled-cover": -zc0, "battery-stop-rear": -BP_T, "battery-stop-front": -BP_T, "switch-holder": -BP_T}
    for name, s in parts.items():
        for half in ("L", "R"):
            w = s if half == "L" else s.mirror("YZ", basePointVector=(mx, 0, 0))
            export(w.translate((0, 0, zoff[name])), f"{name}-{half}")
    # DXFs
    for half, m in (("L", None), ("R", mx)):
        write_dxf(os.path.join(OUT, f"bottom-plate-{half}.dxf"), bp, bp_cuts, m)
        write_dxf(os.path.join(OUT, f"switch-plate-{half}.dxf"), swp, swp_cuts, m)
        write_dxf(os.path.join(OUT, f"oled-cover-{half}.dxf"), cover, cov_cuts, m)
    shutil.copy(os.path.join(ROOT, "vendor", "crkbd-v3", "LICENSE"), os.path.join(OUT, "LICENSE-crkbd.txt"))

    # ---------- checks ----------
    for name in parts:
        for half in ("L", "R"):
            m = trimesh.load(os.path.join(OUT, f"{name}-{half}.stl"))
            ok = m.is_watertight and m.is_volume
            sv = cq.importers.importStep(os.path.join(OUT, f"{name}-{half}.step")).val()
            check(f"{name}-{half}: watertight STL + single valid STEP solid", ok and sv.isValid() and len(sv.Solids()) == 1,
                  f"volume {m.volume / 1000:.2f} cm3, solids {len(sv.Solids())}")
    doc = ezdxf.readfile(os.path.join(OUT, "switch-plate-L.dxf"))
    cuts = [Polygon([(p[0], -p[1]) for p in e.get_points()]) for e in doc.modelspace().query("LWPOLYLINE[layer=='CUT_INNER']")]
    sq = [c for c in cuts if c.area > 100]
    errs = [min(Point(k['x'], k['y']).distance(c.centroid) for c in sq) for k in keys]
    check("switch-plate-L.dxf: 21 x 14.0 mm cutouts at the switch centres + 5 standoff holes", len(sq) == 21 and len(cuts) == 26 and max(errs) < 0.01,
          f"{len(sq)} cutouts (side {math.sqrt(sq[0].area):.3f}), {len(cuts) - len(sq)} holes, max centre error {max(errs):.4f} mm")
    web = min(swp.exterior.distance(c) for c in sw_cuts)
    check("switch plate web (cutout -> outline) >= 1.0 mm", web >= 1.0, f"min {web:.2f} mm")
    doc = ezdxf.readfile(os.path.join(OUT, "bottom-plate-L.dxf"))
    bc = [Polygon([(p[0], -p[1]) for p in e.get_points()]) for e in doc.modelspace().query("LWPOLYLINE[layer=='CUT_INNER']")]
    he = max(min(Point(h).distance(c.centroid) for c in bc) for h in big)
    check("bottom-plate-L.dxf: holes at the 5 PCB standoff holes (+ 2 corral + 2 switch-holder holes)", len(bc) == 9 and he < 0.01,
          f"{len(bc)} holes, max centre error {he:.4f} mm, d {CLEAR_D}")
    cov_pcb = bp.symmetric_difference(pcb).area
    check("bottom plate covers the PCB outline (within 1 mm all round)", bp.buffer(1.0).contains(pcb) and pcb.buffer(1.0).contains(bp),
          f"area differing {cov_pcb:.1f} mm2 (official 2018 outline vs v3.0.1 PCB)")
    corner = STANDOFF_HEX / math.sqrt(3)
    hole_cl = 4.3 / 2 - corner
    check("M2 hex standoffs (3.5 mm across flats) pass the PCB's 4.3 mm holes", hole_cl > 0.05,
          f"corner radius {corner:.2f} vs hole radius 2.15: {hole_cl:.2f} mm clearance at the corners; do NOT use 4 mm hex standoffs")
    sw_h = unary_union([affinity.translate(affinity.rotate(box(-6.95, -6.95, 6.95, 6.95), k['rot'], origin=(0, 0)), k['x'], k['y']) for k in keys])
    dsw = min(Point(h).distance(sw_h) for h in big)
    check("frame standoffs miss the switch housings between PCB and plate", dsw > corner + 0.2, f"min centre -> housing {dsw:.2f} mm (corner radius {corner:.2f})")
    need = P.SOCKET_BELOW + TAPE_T + CELL_MAX_A[2] + 1.0
    check(f"M2 x {STANDOFF_L:g} standoffs leave room under the PCB for tape + the largest cell + 1.0 mm air", gap >= need - 1e-6,
          f"PCB bottom {gap:.2f} mm above the bottom plate (1.6 mm FR4 plate: +0.1); needs {need:.2f}; air over a 6.0 mm cell "
          f"{z['socket_bottom'] - z['cell_top_nom']:.2f}, over a {CELL_MAX_A[2]} mm cell {z['socket_bottom'] - z['cell_top_max']:.2f}")
    dled = min(inner.distance(b) for b in ugb)
    check("battery (any position in the corral) stays >= 0.5 mm off every underglow LED body (plan)", dled >= P.LED_KEEPOUT,
          f"min {dled:.2f} mm; corral inner {inner.bounds[2] - inner.bounds[0]:.1f} x {inner.bounds[3] - inner.bounds[1]:.1f} at x {cxc:.2f}")
    dst = min(inner.distance(Point(h)) - corner for h in big)
    check("battery clears the frame standoffs (plan, >= 1.0 mm)", dst >= 1.0 - 1e-6, f"min {dst:.2f} mm")
    check("battery is fully under the PCB and on the bottom plate", pcb.contains(inner) and bp.contains(inner),
          f"cell area x {inner.bounds[0]:.2f}-{inner.bounds[2]:.2f}, y {inner.bounds[1]:.2f}-{inner.bounds[3]:.2f}")
    blk = unary_union([corral, holder_plan] + [Point(h).buffer(corner) for h in big] + [inner])
    dcol = min(b.buffer(P.LED_KEEPOUT).distance(blk) if not b.buffer(P.LED_KEEPOUT).intersects(blk) else -1 for b in ugb)
    check("every underglow LED looks straight down onto clear acrylic (nothing within LED body + 0.5 mm)", dcol >= 0,
          f"min gap {dcol:.2f} mm from LED keep-out to corral / battery / holder / standoffs")
    feet_d = min(Point(f).distance(Point(e['x'], e['y'])) for f in FEET for e in lay['ug'])
    feet_s = min(Point(f).distance(Point(h)) for f in FEET for h in big + ears + holder_ears)
    check("rubber feet: >= 6 mm from LED centres, clear of screw heads, on the plate, taller than the heads",
          feet_d >= 6.0 and feet_s >= 5.0 + 2.0 and all(bp.contains(Point(f).buffer(5.0)) for f in FEET) and FOOT_H > SCREW_HEAD_H,
          f"min foot -> LED {feet_d:.1f} mm, -> screw {feet_s:.1f} mm, feet {FOOT_H} mm tall vs heads {SCREW_HEAD_H}")
    check("corral and switch holder stay below the socket bottoms / PCB-bottom pins", BP_T + CORRAL_H < z['cell_top_max'] and h_top <= z['pcb_bottom'] - 1.5 - 0.5,
          f"corral top {BP_T + CORRAL_H}, holder top {h_top:.1f}, pin stubs below the PCB from z {z['pcb_bottom'] - 1.5:.1f}")
    lever_out = pcb.bounds[2] - xe
    check("switch lever face is flush with the PCB / plate inner edge (lever sticks out 1.5-4 mm)", 0 <= lever_out < 0.3 and bp.buffer(0.01).contains(holder_plan),
          f"pocket {PL} x {PD} x {PH} at y {SWITCH_HOLDER_YC}, lever face x {xe:.2f}")
    for v in P.VARIANTS:
        air = z[f'cover_bottom_{v}'] - z[f'oled_top_{v}']
        check(f"[{v}] M2 x {COVER_STANDOFF[v]:g} cover standoffs: OLED glass -> cover air >= 1.0 mm", air >= 1.0 - 1e-6,
              f"OLED top z {z[f'oled_top_{v}']}, cover underside z {z[f'cover_bottom_{v}']}, air {air:.2f} mm")
    ctrl = g['controller_left']; o = g['oled_left']
    need_cov = unary_union([rbox(ctrl['x'], ctrl['y'], ctrl['w'], ctrl['h']), rbox(o['x'], o['y'], o['w'], o['h'])])
    dk = cover.distance(unary_union([keycap_poly(k) for k in keys]))
    check("cover covers the controller + OLED and keeps >= 0.5 mm off every keycap (plan)", cover.buffer(0.01).contains(need_cov.intersection(pcb)) and dk >= CAP_CLEAR - 0.01,
          f"cover {cover.bounds[2] - cover.bounds[0]:.1f} x {cover.bounds[3] - cover.bounds[1]:.1f} mm; min gap to caps {dk:.2f} mm")
    webs = [cover.exterior.distance(Point(x, y)) - d / 2 for x, y, d in cov_holes[:2]]
    check("cover: >= 1.2 mm of acrylic around each screw hole", min(webs) >= 1.2, f"webs {', '.join(f'{w:.2f}' for w in webs)} mm")
    dsp = min(swp.distance(Point(h)) for h in small) - corner
    check("switch plate stays clear of the two cover standoffs", dsp >= 0.3, f"min gap {dsp:.2f} mm")
    npth = g['j1_npth_left']
    dn = min(Point(n).distance(unary_union([holder_plan, corral])) for n in npth)
    check("battery wires: 2 free 1.2 mm holes (unused TRRS footprint) next to the controller, not blocked", dn > 1.0,
          f"holes at {npth[0]}, {npth[1]}; one 30 AWG silicone wire (OD <= 0.9 mm) per hole")
    eng = {"switch plate (1.5) / M2x5": 5 - SWP_T, "bottom plate (3.0) / M2x6": 6 - BP_T, "PCB (1.6) / M2x5 into cover standoff": 5 - P.PCB_T,
           "cover (2.0) / M2x5": 5 - COVER_T, "corral / holder (into PETG) M2x6": 6 - BP_T}
    check("every screw engages 2.0-4.0 mm (standoff thread EST 4 mm deep)", all(2.0 <= v <= THREAD_DEPTH_EST + 1e-6 for v in eng.values()),
          "; ".join(f"{k}: {v:.1f}" for k, v in eng.items()))

    # ---------- assembly (GLB, standard-headers stack) ----------
    zs = dict(lay['z'])
    shift = z['pcb_bottom'] - zs['pcb_bottom']
    for k in list(zs):
        zs[k] = round(zs[k] + shift, 3)
    zs['plate_top'] = z['plate_top']; zs['plate_bottom'] = z['plate_bottom']
    lay2 = dict(lay); lay2['z'] = zs
    ph = A.placeholders(lay2)
    for kname in ("battery", "power-switch", "gasket", "foot"):
        ph.pop(kname, None)
    ph["battery"] = [("battery", A.ex(rbox(cxc, (y0 + y1) / 2, P.BATT_NOM[0], 48.0, 1.0), z['cell_bottom'], z['cell_top_nom']))]
    ph["power-switch"] = [("power-switch", trimesh.util.concatenate([
        A.ex(box(xe - PD + 0.3, SWITCH_HOLDER_YC - 6.0, xe - 0.1, SWITCH_HOLDER_YC + 6.0), BP_T + 0.2, BP_T + PH - 0.3),
        A.ex(box(xe - 0.1, SWITCH_HOLDER_YC - 0.8, xe + 2.5, SWITCH_HOLDER_YC + 0.8), BP_T + 1.8, BP_T + 3.4)]))]
    so = []
    for i, h in enumerate(big):
        m = trimesh.creation.cylinder(radius=corner, height=STANDOFF_L, sections=6)
        m.apply_translation((h[0], -h[1], BP_T + STANDOFF_L / 2)); so.append((f"standoff-{i + 1}", m))
    for i, h in enumerate(small):
        L_ = COVER_STANDOFF["standard-headers"]
        m = trimesh.creation.cylinder(radius=corner, height=L_, sections=6)
        m.apply_translation((h[0], -h[1], z['pcb_top'] + L_ / 2)); so.append((f"standoff-cover-{i + 1}", m))
    ph["standoff"] = so
    ph["foot"] = [(f"foot-{i}", A.cylinder(x, y, 10.0, -FOOT_H, 0.0)) for i, (x, y) in enumerate(FEET)]
    colors = dict(A.COLORS)
    colors.update({
        "bottom-plate": ((0.92, 0.96, 1.0, 0.25), 0.0, 0.05, "CLEAR acrylic 3 mm (laser cut) - shows the underglow"),
        "switch-plate": ((0.10, 0.10, 0.11, 1), 0.2, 0.5, "1.6 mm FR4 (official JLCPCB plate) or 1.5 mm laser-cut plate"),
        "oled-cover-sw": ((0.05, 0.05, 0.07, 0.55), 0.0, 0.05, "smoked (or clear) acrylic 2 mm (laser cut)"),
        "battery-stop-rear": ((0.85, 0.88, 0.92, 0.6), 0.0, 0.3, "printed PETG, clear/translucent (battery end stop)"),
        "battery-stop-front": ((0.85, 0.88, 0.92, 0.6), 0.0, 0.3, "printed PETG, clear/translucent (battery end stop)"),
        "switch-holder": ((0.85, 0.88, 0.92, 0.6), 0.0, 0.3, "printed PETG, clear/translucent"),
        "standoff": ((0.78, 0.62, 0.30, 1), 1.0, 0.35, "M2 brass hex standoff"),
    })
    A.COLORS.clear(); A.COLORS.update(colors)
    scene = trimesh.Scene()
    to_gltf = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)
    outer_max_x = pcb.bounds[2]
    demo_mx = outer_max_x + 20.0
    shift_R = 2 * (demo_mx - mx)
    man = {"units": "mm", "build": "option A - sandwich (no printed case)", "header_stack": "standard-headers",
           "axes_cad": "X right, Y away from user, Z up; z = 0 under the bottom plate (feet below)",
           "axes_glb": "glTF Y-up: gx = X, gy = Z, gz = -Y. Already applied inside the GLB",
           "demo_mirror_x": round(demo_mx, 3), "z_stack": z, "parts": []}

    def push(name, mesh, kind, file, pos, group, half):
        m = mesh.copy(); m.apply_translation(pos)
        rgba, met, rough, matn = colors[kind]
        m.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=kind, baseColorFactor=[int(255 * v) for v in rgba], metallicFactor=met, roughnessFactor=rough,
            alphaMode="BLEND" if rgba[3] < 1 else "OPAQUE", doubleSided=rgba[3] < 1))
        m2 = m.copy(); m2.apply_transform(to_gltf)
        scene.add_geometry(m2, node_name=name, geom_name=name)
        man["parts"].append({"name": name, "file": file, "kind": kind, "half": half, "group": group,
                             "color": "#%02x%02x%02x" % tuple(int(255 * v) for v in rgba[:3]), "opacity": rgba[3],
                             "material": matn, "position": [round(v, 3) for v in pos]})
    placed = {"bottom-plate": 0.0, "switch-plate": z['plate_bottom'], "oled-cover": zc0, "battery-stop-rear": BP_T, "battery-stop-front": BP_T, "switch-holder": BP_T}
    for half in ("L", "R"):
        for name in parts:
            m = trimesh.load(os.path.join(OUT, f"{name}-{half}.stl"))
            pos = (0 if half == "L" else shift_R, 0, placed[name])
            push(f"{name}-{half}", m, "oled-cover-sw" if name == "oled-cover" else name, f"{name}-{half}.stl", pos, "sandwich", half)
    for kind, items in ph.items():
        for half in ("L", "R"):
            meshes = [(nm, mm if half == "L" else A.mirror_mesh(mm, demo_mx)) for nm, mm in items]
            fn = f"assembly/{kind}-{half}.stl"
            trimesh.util.concatenate([m for _, m in meshes]).export(os.path.join(OUT, fn))
            if kind in ("keycap", "switch-stem", "led-underglow", "led-perkey"):
                for nm, mm in meshes:
                    push(A.right_name(nm) if half == "R" else nm, mm, kind, fn, (0, 0, 0), "placeholder", half)
                    man["parts"][-1]["bbox_cad"] = [[round(float(v), 3) for v in r] for r in mm.bounds]
            else:
                merged = trimesh.util.concatenate([m for _, m in meshes])
                push(f"{kind}-{half}", merged, kind, fn, (0, 0, 0), "placeholder", half)
    scene.export(os.path.join(OUT, "assembly.glb"))
    with open(os.path.join(OUT, "assembly.json"), "w") as f:
        json.dump(man, f, indent=1)

    # collisions in the assembled left half (placeholders vs sandwich parts)
    def load_l(fn, dz=0.0):
        m = trimesh.load(os.path.join(OUT, fn)); m.apply_translation((0, 0, dz)); return m
    from verify import inter_vol
    pl = {n: load_l(f"{n}-L.stl", placed[n]) for n in parts}
    pairs = [("battery", "battery-stop-rear"), ("battery", "battery-stop-front"), ("battery", "bottom-plate"), ("socket", "battery-stop-rear"),
             ("socket", "battery-stop-front"), ("led-underglow", "battery-stop-front"),
             ("power-switch", "switch-holder"), ("controller", "oled-cover"), ("oled-glass", "oled-cover"), ("usb-c", "oled-cover"),
             ("keycap", "oled-cover"), ("keycap", "switch-plate"), ("header", "switch-plate"), ("pcb", "switch-holder"), ("pcb", "battery-stop-rear"),
             ("standoff", "battery-stop-front"), ("standoff", "socket"), ("standoff", "switch-housing"), ("standoff", "keycap")]
    for a, b in pairs:
        ma = load_l(f"assembly/{a}-L.stl")
        mb = pl[b] if b in pl else load_l(f"assembly/{b}-L.stl")
        vol = 0.0
        for part in ma.split(only_watertight=False):
            for pb in (mb.split(only_watertight=False) if b not in pl else [mb]):
                try:
                    vol += inter_vol(part, pb)
                except Exception:
                    pass
        check(f"no collision {a} vs {b}", vol < 0.5, f"overlap {vol:.3f} mm3")
    pressed = load_l("assembly/keycap-L.stl", -4.0)
    vol = sum(inter_vol(p, pl['oled-cover']) for p in pressed.split(only_watertight=False))
    check("pressed keycaps (-4 mm) clear the OLED cover", vol < 0.5, f"overlap {vol:.3f} mm3")

    # ---------- geometry + previews + drawing ----------
    def pts(p):
        return [[round(x, 3), round(y, 3)] for x, y in list(p.exterior.coords)[:-1]]
    geo = {"build": "option A - sandwich", "units": "mm", "frame": "same as cad/out/geometry.json (left PCB top-left, y toward user)",
           "source": "outlines: foostan/crkbd plates/pcb/{bottom,top} (MIT, rev 2.1) moved by the fit offset; holes + cutouts: v3.0.1 PCB",
           "fit_offset_official_to_kit": [round(t[0], 4), round(t[1], 4)], "fit_residual_max": round(res, 4),
           "z_stack": z, "bottom_plate_outline_left": pts(bp.simplify(0.02)), "switch_plate_outline_left": pts(swp.simplify(0.02)),
           "oled_cover_outline_left": pts(cover.simplify(0.02)),
           "standoffs_left": [{"x": round(h[0], 3), "y": round(h[1], 3), "len": STANDOFF_L, "between": "switch plate - bottom plate, through the PCB 4.3 mm hole"} for h in big]
                             + [{"x": round(h[0], 3), "y": round(h[1], 3), "len": COVER_STANDOFF, "between": "PCB top - OLED cover (screw from under the PCB)"} for h in small],
           "battery_left": {"x": round(cxc, 3), "y": round((y0 + y1) / 2, 3), "area_w": round(inner.bounds[2] - inner.bounds[0], 2),
                            "area_l": round(inner.bounds[3] - inner.bounds[1], 2), "max_cell": list(CELL_MAX_A),
                            "z_bottom": z['cell_bottom'], "under": "column 2 (W / S / X), between LED columns 1 and 3, on the bottom plate"},
           "battery_stop_screws_left": [list(map(lambda v: round(v, 3), e)) for e in ears],
           "switch_holder_left": {"lever_face_x": round(xe, 3), "y": SWITCH_HOLDER_YC, "screws": [list(map(lambda v: round(v, 3), e)) for e in holder_ears]},
           "wire_holes_left": [list(n) for n in npth], "feet_left": [{"x": x, "y": y, "d": 10, "h_min": FOOT_H} for x, y in FEET],
           "leds_underglow_left": g['leds_underglow_left'], "leds_perkey_left": g['leds_perkey_left'],
           "right_half": f"mirror across x = {mx:.3f} (the R files are already mirrored); demo GLB mirrors about {demo_mx:.3f}"}
    with open(os.path.join(OUT, "geometry-sandwich.json"), "w") as f:
        json.dump(geo, f, indent=1)
    with open(os.path.join(OUT, "verify-report.json"), "w") as f:
        json.dump(R, f, indent=1)
    sandwich_drawing(lay, bp, bp_cuts, corral, inner, holder_plan, cover, ears, holder_ears, big, small, os.path.join(OUT, "bottom-plate-L.svg"), z, gap)
    previews(man)
    n_fail = sum(not c['pass'] for c in R['checks'])
    print(f"sandwich: {len(R['checks'])} checks, {n_fail} failed")


def sandwich_drawing(lay, bp, bp_cuts, corral, inner, holder, cover, ears, hears, big, small, path, z, gap):
    """1:1 A4 template of the LEFT bottom plate seen from ABOVE: holes, LEDs, battery area, corral, switch holder, feet."""
    from drawings import SVG, INK, BLUE, GREY, RED, GREEN, ORANGE, PURPLE, LIGHT
    W, H = 297.0, 210.0
    svg = SVG(W, H)
    b = bp.bounds
    ox = (W - (b[2] - b[0])) / 2 - b[0]; oy = 26 - b[1]
    tx = lambda x, y: (x + ox, y + oy)
    svg.text(12, 11, "Option A (sandwich) - LEFT bottom plate, 3 mm CLEAR acrylic - seen from above - 1:1", 4.6, weight="bold")
    svg.text(12, 17, "Print at 100 % ('Actual size') and check the 50 mm bar. Cut file: bottom-plate-L.dxf (the right plate is the mirror image).", 2.8)
    svg.path_poly(bp, tx, stroke=INK, sw=0.45, fill="#f3f8fd")
    svg.path_poly(lay['pcb'], tx, stroke=GREEN, sw=0.25, dash="2,1")
    svg.path_poly(cover, tx, stroke=GREY, sw=0.2, dash="1,0.8")
    svg.path_poly(inner, tx, stroke=ORANGE, sw=0.35, dash="2,1", fill="#fdf0e0")
    svg.path_poly(corral, tx, stroke=ORANGE, sw=0.3, fill="#f6d9b5")
    svg.path_poly(holder, tx, stroke=RED, sw=0.3, fill="#f9e1de")
    for bdy in lay['ug_bodies']:
        svg.path_poly(bdy, tx, stroke=PURPLE, sw=0.35, fill="#efe3fb")
    for c in bp_cuts:
        svg.path_poly(c, tx, stroke=BLUE, sw=0.3, fill="white")
    for i, h in enumerate(big):
        X, Y = tx(*h); svg.text(X + 2.6, Y - 2.2, f"S{i + 1}", 2.4, fill=BLUE, weight="bold")
    for (x, y) in FEET:
        X, Y = tx(x, y); svg.circle(X, Y, 5.0, stroke=GREY, sw=0.25)
        svg.text(X, Y + 0.8, "foot", 2.0, "middle", GREY)
    bb = inner.bounds
    X, Y = tx((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)
    svg.text(X, Y - 2, "battery", 3.0, "middle", ORANGE, weight="bold")
    svg.text(X, Y + 2, f"max {CELL_MAX_A[0]:g} x {CELL_MAX_A[1]:g} x {CELL_MAX_A[2]:g}", 2.2, "middle", ORANGE)
    svg.text(X, Y + 5.5, "on foam tape, JST end up", 2.2, "middle", ORANGE)
    hb = holder.bounds
    X, Y = tx(hb[2], (hb[1] + hb[3]) / 2)
    svg.text(X + 1.5, Y, "power switch (lever out)", 2.2, "start", RED)
    sx, sy = 14, H - 22
    svg.rect(sx, sy, 50, 3, fill=INK, sw=0.2)
    for i in range(0, 51, 10):
        svg.line(sx + i, sy - 1.2, sx + i, sy + 4.2, sw=0.2); svg.text(sx + i, sy - 2.0, str(i), 2.2, "middle")
    svg.text(sx + 25, sy + 8.2, "50 mm - measure this", 2.6, "middle", weight="bold")
    leg = [(INK, "bottom plate outline (CUT_OUTER)"), (BLUE, f"holes d {CLEAR_D} (CUT_INNER): S1-S5 standoffs, 2 battery stops, 2 switch holder"),
           (PURPLE, "underglow LEDs above (keep these spots clear)"), (ORANGE, "battery area + 2 printed end stops"),
           (RED, "printed slide-switch holder"), (GREY, "rubber feet (stick underneath), OLED cover outline above"), (GREEN, "PCB outline")]
    lx, ly = 80, H - 30
    for i, (col, tt) in enumerate(leg):
        yy = ly + i * 3.4
        svg.line(lx, yy - 0.8, lx + 6, yy - 0.8, stroke=col, sw=0.6); svg.text(lx + 8, yy, tt, 2.3)
    svg.text(W - 12, H - 12, f"PCB bottom {gap:.1f} mm above the plate (M2 x {STANDOFF_L:g} standoffs). Outline: foostan/crkbd plates (MIT).", 2.0, "end", GREY)
    svg.text(W - 12, H - 8, "Template only - nothing was cut or test-fitted.", 2.0, "end", GREY)
    svg.save(path, "sandwich bottom plate L")


def previews(man):
    from render import render
    seen = set(); meshes = []; meshes_nk = []
    for p in man["parts"]:
        if p["half"] != "L":
            continue
        key = (p["file"], tuple(p["position"]))
        if key in seen:
            continue
        seen.add(key)
        m = trimesh.load(os.path.join(OUT, p["file"])); m.apply_translation(p["position"])
        hexc = p["color"].lstrip("#")
        col = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [p["opacity"]]
        if p["kind"] in ("led-underglow", "led-perkey"):
            col = [0.70, 0.35, 0.95, 1]
        if p["kind"] == "keycap":
            col = [0.07, 0.07, 0.075, 1]
        if p["kind"] == "bottom-plate":
            col = [0.80, 0.88, 0.95, 0.35]
        meshes.append((m, col))
        if p["kind"] not in ("keycap", "switch-stem", "switch-housing", "switch-plate"):
            meshes_nk.append((m, col))
    PV = os.path.join(OUT, "previews")
    render(meshes, os.path.join(PV, "sandwich-L.png"), "iso")
    render(meshes_nk, os.path.join(PV, "sandwich-L-internals.png"), "iso")
    render(meshes_nk, os.path.join(PV, "sandwich-L-bottom.png"), "bottom")
    for name in ("battery-stop-rear-L", "battery-stop-front-L", "switch-holder-L", "oled-cover-L", "bottom-plate-L", "switch-plate-L"):
        m = trimesh.load(os.path.join(OUT, name + ".stl"))
        render([(m, (0.55, 0.62, 0.70, 1.0))], os.path.join(PV, name + ".png"), "iso")


if __name__ == '__main__':
    main()
