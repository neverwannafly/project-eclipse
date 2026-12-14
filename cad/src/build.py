"""Build all case solids with CadQuery and export STEP / STL / DXF.

Run:  .venv/bin/python src/build.py
2D layout is in screen coords (y down). 3D model uses X = x, Y = -y, Z up, so the
part is physically correct (left half really is the left half).
"""
import json, math, os, sys
import cadquery as cq
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import params as P
from layout import make_layout, write_geometry_json, rbox
from geometry import switch_cut_poly, keycap_poly

ROOT = os.path.dirname(HERE)
OUT = os.environ.get("ECLIPSE_OUT", os.path.join(ROOT, "out", P.VARIANT))


# ---------------- shapely -> cadquery helpers ----------------

def _ring(coords):
    pts = [(float(x), -float(y)) for x, y in list(coords)[:-1]]
    # drop near-duplicate consecutive points
    clean = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, clean[-1]) > 1e-3:
            clean.append(p)
    if math.dist(clean[0], clean[-1]) < 1e-3:
        clean.pop()
    return clean


def prism(poly, z0, z1, taper=0.0):
    """Extrude a shapely (Multi)Polygon (screen coords) from z0 to z1. Holes respected."""
    geoms = poly.geoms if hasattr(poly, 'geoms') else [poly]
    solid = None
    for g in geoms:
        if g.is_empty or g.area < 1e-4:
            continue
        g = g.simplify(0.01)
        wp = cq.Workplane("XY").workplane(offset=z0).polyline(_ring(g.exterior.coords)).close()
        s = wp.extrude(z1 - z0, taper=taper) if taper else wp.extrude(z1 - z0)
        for h in g.interiors:
            hs = cq.Workplane("XY").workplane(offset=z0 - 0.1).polyline(_ring(h.coords)).close().extrude(z1 - z0 + 0.2)
            s = s.cut(hs)
        solid = s if solid is None else solid.union(s)
    return solid


def cyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, -y).circle(d / 2).extrude(z1 - z0)


def chamfered_prism(poly, z0, z1, c_top=0.0, c_bot=0.0):
    """Prism with chamfers on its top / bottom outline edges (native OCC chamfer)."""
    body = prism(poly, z0, z1)
    if c_bot > 0:
        body = body.faces("<Z").chamfer(c_bot)
    if c_top > 0:
        for c in (c_top, c_top * 0.7, c_top * 0.5):
            try:
                body = body.faces(">Z").chamfer(c)
                break
            except Exception:
                print(f"  chamfer {c:.2f} failed, trying smaller", flush=True)
    return body


def text_cut(txt, x, y, z0, depth, size=6.0, mirror=False):
    t = cq.Workplane("XY").workplane(offset=z0).center(x, -y).text(txt, size, depth, kind="bold", halign="center", valign="center")
    if mirror:
        t = t.mirror("YZ", basePointVector=(x, 0, 0))
    return t


# ---------------- parts ----------------

def build_tray(lay):
    z = lay['z']
    outer = lay['case_outer']
    tray = chamfered_prism(outer, 0.0, z['split'], c_bot=P.BOTTOM_CHAMFER)
    # interior cavity
    tray = tray.cut(prism(lay['inner'], P.FLOOR, z['split'] + 1))
    # screw bosses inside (re-add material around the counterbores, below the sockets)
    for (x, y) in lay['screws']:
        boss = Point(x, y).buffer(P.SCREW_BOSS_D / 2, quad_segs=16).intersection(lay['case_outer'])
        tray = tray.union(prism(boss, P.FLOOR - 0.01, P.SCREW_BOSS_H))
        # and keep a sleeve around the screw shank all the way up inside the wall
    # battery pocket (sunk into the floor) + a low locating rim is the floor itself
    tray = tray.cut(prism(lay['batt'], z['batt_pocket_floor'], P.FLOOR + 0.1))
    # screws: clearance hole + counterbore from below
    for (x, y) in lay['screws']:
        tray = tray.cut(cyl(x, y, P.SCREW_CLEAR_D, -1, z['split'] + 1))
        tray = tray.cut(cyl(x, y, P.SCREW_HEAD_D, -1, P.SCREW_HEAD_DEPTH))
    # battery wire grooves in the floor (Rev B.1)
    tray = tray.cut(prism(lay['wire_grooves'], P.FLOOR - 1.0, P.FLOOR + 0.1))
    # USB slot (rounded rectangle through the wall)
    tray = tray.cut(usb_cutter(lay))
    # power switch: body pocket open to the inside + lever slot through the outer skin
    zp0 = P.FLOOR
    tray = tray.cut(prism(lay['psw_pocket'], zp0, zp0 + P.PSW_BODY[2]))
    zc = zp0 + P.PSW_BODY[2] / 2
    tray = tray.cut(prism(lay['psw_slot'], zc - P.PSW_LEVER_SLOT[1] / 2, zc + P.PSW_LEVER_SLOT[1] / 2))
    # wire channel from the switch pocket into the cavity is the open pocket face (no extra cut needed)
    # rubber feet recesses
    for (x, y) in lay['feet']:
        tray = tray.cut(cyl(x, y, P.FOOT_D, -1, P.FOOT_DEPTH))
    return tray


def usb_cutter(lay):
    z = lay['z']
    w, h, r = P.USB_SLOT_W, P.USB_SLOT_H, P.USB_SLOT_R
    y_in = lay['g']['pcb_outline_left'][10][1] - P.PCB_CLEAR + 0.6   # slightly into the cavity
    length = P.CASE_OFFSET + 4
    cut = (cq.Workplane("XZ", origin=(lay['usb_x'], -y_in, z['usb_center']))
           .rect(w, h).extrude(-length))  # XZ normal is -Y, so negative = toward +Y (outward)
    cut = cut.edges("|Y").fillet(r)
    return cut


def build_frame(lay):
    z = lay['z']
    outer = lay['case_outer']
    ring_z0, ring_z1 = z['split'], z['case_top']
    frame = chamfered_prism(outer, ring_z0, ring_z1, c_top=P.TOP_CHAMFER)
    frame = frame.cut(prism(lay['inner'], ring_z0 - 1, ring_z1 + 1))
    # OLED tower: raised block over the controller column
    tz = lay['tower_zone']
    # chamfer two simple prisms separately, then intersect (robust in OCC)
    tower = chamfered_prism(lay['tower_box'], ring_z0, z['tower_top'], c_top=P.TOP_CHAMFER).intersect(
        chamfered_prism(outer, ring_z0, z['tower_top'], c_top=P.TOP_CHAMFER))
    tower = tower.cut(prism(lay['tower_void'], ring_z0 - 1, z['tower_roof_under']))
    frame = frame.union(tower)
    # window + acrylic recess + reset pin hole
    frame = frame.cut(prism(lay['oled_win'], z['tower_roof_under'] - 1, z['tower_top'] + 1))
    frame = frame.cut(prism(lay['oled_cover'].buffer(0.15), z['cover_bottom'], z['tower_top'] + 1))
    frame = frame.cut(prism(lay['reset_hole'], z['tower_roof_under'] - 1, z['tower_top'] + 1))
    # gasket tab pockets (from below)
    for tp in lay['tab_pockets']:
        frame = frame.cut(prism(tp.intersection(lay['case_outer'].buffer(-1.5)), ring_z0 - 1, z['tab_pocket_top']))
    # heat-set insert holes from below
    for (x, y) in lay['screws']:
        frame = frame.cut(cyl(x, y, P.INSERT_HOLE_D, ring_z0 - 1, ring_z0 + P.INSERT_HOLE_DEPTH))
    frame = frame.cut(usb_cutter(lay))
    return frame


def build_plate(lay):
    z = lay['z']
    plate = prism(lay['plate_with_tabs'], z['plate_bottom'], z['plate_top'])
    cuts = [switch_cut_poly(k) for k in lay['g']['keys_left']]
    for c in cuts:
        plate = plate.cut(prism(c, z['plate_bottom'] - 1, z['plate_top'] + 1))
    return plate, cuts


def build_cover(lay):
    z = lay['z']
    return prism(lay['oled_cover'], z['cover_bottom'], z['cover_bottom'] + P.OLED_COVER_T)


def build_coupon():
    """Calibration coupon: 3 switch holes (13.9 / 14.0 / 14.1) in a 1.5 mm plate + insert test boss."""
    W, H = 66.0, 24.0
    base = cq.Workplane("XY").rect(W, H).extrude(P.PLATE_T).edges("|Z").fillet(3)
    xs = [-21.0, 0.0, 21.0]
    for x, s in zip(xs, P.COUPON_SIZES):
        base = base.cut(cq.Workplane("XY").center(x, 1.0).rect(s, s).extrude(5).translate((0, 0, -1)))
        base = base.cut(cq.Workplane("XY").workplane(offset=P.PLATE_T - 0.4).center(x, -10.0)
                        .text(f"{s:.1f}", 3.0, 0.5, kind="bold", halign="center", valign="center"))
    # insert test strip: three bosses with 2.8 / 3.0 / 3.2 mm holes (press an insert into each, keep the best)
    strip = cq.Workplane("XY").center(0, -H / 2 - 5.0).rect(W, 10.0).extrude(P.PLATE_T)
    base = base.union(strip)
    for x, d in zip(xs, (2.8, 3.0, 3.2)):
        base = base.union(cq.Workplane("XY").center(x, -H / 2 - 5.0).circle(4.0).extrude(6.0))
        base = base.cut(cq.Workplane("XY").center(x, -H / 2 - 5.0).circle(d / 2).extrude(10).translate((0, 0, 1.5)))
        base = base.cut(cq.Workplane("XY").workplane(offset=P.PLATE_T - 0.4).center(x + 8.5, -H / 2 - 5.0)
                        .text(f"{d:.1f}", 2.6, 0.5, kind="bold", halign="center", valign="center"))
    return base


def build_tent_foot(h=11.0):
    """Optional tall foot that plugs into a 10.5 mm foot recess. Two of them on the inner side tent a half ~4 deg."""
    f = cq.Workplane("XY").circle(P.FOOT_D / 2 - 0.15).extrude(P.FOOT_DEPTH - 0.1)
    f = f.union(cq.Workplane("XY").workplane(offset=-(h - P.FOOT_DEPTH)).circle(8.0).workplane(offset=h - P.FOOT_DEPTH).circle(6.0).loft())
    return f.edges("<Z").fillet(1.0)


# ---------------- export ----------------

def mirror_part(wp, mx):
    return wp.mirror("YZ", basePointVector=(mx, 0, 0))


def export(wp, name, step=True, stl=True):
    shape = wp.val() if hasattr(wp, 'val') else wp
    if step:
        cq.exporters.export(wp, os.path.join(OUT, name + ".step"))
    if stl:
        cq.exporters.export(wp, os.path.join(OUT, name + ".stl"), tolerance=0.02, angularTolerance=0.15)


def export_plate_dxf(lay, cuts, name, mirror_x=None):
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    doc.layers.add("CUT_OUTER", color=1)
    doc.layers.add("CUT_INNER", color=5)

    def fx(x):
        return 2 * mirror_x - x if mirror_x is not None else x

    def add(poly, layer):
        pts = [(fx(x), -y) for x, y in list(poly.exterior.coords)]
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": layer})
    pl = lay['plate_with_tabs']
    for g in (pl.geoms if hasattr(pl, 'geoms') else [pl]):
        add(g.simplify(0.005), "CUT_OUTER")
    for c in cuts:
        add(c, "CUT_INNER")
    doc.saveas(os.path.join(OUT, name + ".dxf"))


def export_cover_dxf(lay, name, mirror_x=None):
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    pts = [((2 * mirror_x - x) if mirror_x is not None else x, -y) for x, y in lay['oled_cover'].exterior.coords]
    msp.add_lwpolyline(pts, close=True)
    doc.saveas(os.path.join(OUT, name + ".dxf"))


def main():
    os.makedirs(OUT, exist_ok=True)
    lay = make_layout()
    write_geometry_json(lay)
    mx = lay['g']['mirror_x']
    z = lay['z']
    parts = {}
    print("building tray...", flush=True)
    tray = build_tray(lay)
    print("building frame...", flush=True)
    frame = build_frame(lay)
    print("building plate...", flush=True)
    plate, cuts = build_plate(lay)
    cover = build_cover(lay)

    # Rev C: split the tray into an opaque tub (floor + low wall, carries the screw heads) and a translucent light ring
    assert P.RING_Z0 >= P.SCREW_HEAD_DEPTH + 1.0, "screw heads must bear on the tub, not the ring"
    co = lay['case_outer'].bounds
    def zbox(z0, z1):
        return (cq.Workplane("XY").workplane(offset=z0)
                .center((co[0] + co[2]) / 2, -(co[1] + co[3]) / 2).rect(co[2] - co[0] + 20, co[3] - co[1] + 20).extrude(z1 - z0))
    ring = tray.intersect(zbox(P.RING_Z0, z['split'] + 1))
    tray = tray.intersect(zbox(-1, P.RING_Z0))
    # L / R engraving on the underside (never mirrored)
    lx, ly = 30.0, 35.0
    tray_L = tray.cut(text_cut("L", lx, ly, -0.01, 0.6, 10, mirror=True))
    tray_R = mirror_part(tray, mx).cut(text_cut("R", 2 * mx - lx, ly, -0.01, 0.6, 10, mirror=True))

    out = {
        "tray-L": tray_L, "tray-R": tray_R,
        "ring-L": ring, "ring-R": mirror_part(ring, mx),
        "frame-L": frame, "frame-R": mirror_part(frame, mx),
        "plate-L": plate, "plate-R": mirror_part(plate, mx),
        "oled-cover-L": cover, "oled-cover-R": mirror_part(cover, mx),
    }
    for name, wp in out.items():
        print("export", name, flush=True)
        export(wp, name)
    export(build_coupon(), "coupon")
    export(build_tent_foot(), "tent-foot")
    export_plate_dxf(lay, cuts, "plate-L")
    export_plate_dxf(lay, cuts, "plate-R", mirror_x=mx)
    export_cover_dxf(lay, "oled-cover-L")
    export_cover_dxf(lay, "oled-cover-R", mirror_x=mx)
    print("done")


if __name__ == '__main__':
    main()
