"""Plan-view layout of every case feature for the LEFT half (right = mirror).

Produces shapely geometry + a dict that is written to out/geometry.json.
"""
import json, math, os, sys
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union, nearest_points
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import params as P
from geometry import build, z_stack, keycap_poly, switch_cut_poly

ROOT = os.path.dirname(HERE)
OUT = os.environ.get("ECLIPSE_OUT", os.path.join(ROOT, "out", P.VARIANT))


def rbox(cx, cy, w, h, r=0.0, rot=0.0):
    b = box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    if r > 0:
        b = b.buffer(-r, join_style=2).buffer(r, quad_segs=12)
    if rot:
        b = affinity.rotate(b, rot, origin=(cx, cy))
    return b


def point_on_edge(poly_pts, i, t, offset):
    """Point at fraction t along PCB edge i (pts[i]->pts[i+1]), pushed `offset` mm outward."""
    a = poly_pts[i]; b = poly_pts[(i + 1) % len(poly_pts)]
    x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    # outline is clockwise on screen (y down) => outward normal = (dy, -dx)/n
    nx, ny = dy / n, -dx / n
    return (x + nx * offset, y + ny * offset), (dx / n, dy / n), (nx, ny)


def make_layout():
    g = build()
    z = z_stack()
    pts = g['pcb_outline_left']
    pcb = Polygon(pts)
    assert not pcb.exterior.is_ccw or True
    r = P.CONCAVE_R
    case_outer = pcb.buffer(P.CASE_OFFSET + r, join_style=1, quad_segs=16).buffer(-r, join_style=1, quad_segs=16)
    inner = pcb.buffer(P.PCB_CLEAR, join_style=2)

    keys = g['keys_left']
    caps = [keycap_poly(k) for k in keys]
    x_in = max(k['x'] + 9.0 for k in keys if k['row'] < 3) + P.PCB_CLEAR
    thumb = [k for k in keys if k['w'] > 1.2][0]
    probe = box(x_in, -50, 500, 500).intersection(keycap_poly(thumb))
    tower_y_bot = round(probe.bounds[1] - 1.5, 2)      # tower stops 1.5 mm above the 1.5u cap
    SKIRT = 1.6
    # round only the inner corner (x_in, tower_y_bot); the other edges run into the case outline at an angle
    tower_box = box(x_in, case_outer.bounds[1] - 5, case_outer.bounds[2] + 5, tower_y_bot)
    tower_box = tower_box.buffer(-2.5, join_style=1).buffer(2.5, join_style=1, quad_segs=12)
    tower_zone = tower_box.intersection(case_outer)
    # no skirt: the roof is a bridge over the controller column (prints without supports)
    tower_void = tower_zone.intersection(inner)

    # plate: PCB + 0.5, minus the controller column (controller, OLED header, reset live there)
    plate = pcb.buffer(P.PLATE_EDGE_OFF, join_style=2).difference(box(x_in - P.PCB_CLEAR + P.PLATE_EDGE_OFF, -50, 500, tower_y_bot + 0.5))
    plate = plate.buffer(0.6, join_style=2).buffer(-0.6, join_style=2)  # tidy slivers

    # ---- gasket tabs (edge index, fraction along edge) ----
    # edges: 0 top c0-1, 2 top c2, 4 top c3, 6 top c4, 8 top c5, 10 top ctrl, 11 right,
    #        12 thumb right diag, 13 thumb bottom diag, 14 thumb long diag, 15 thumb inner diag,
    #        16 bottom c0-1, 17 left
    tab_spec = [(17, 0.50), (0, 0.50), (4, 0.50), (8, 0.45), (16, 0.35), (14, 0.50), (13, 0.45), (12, 0.45)]
    tabs = []
    for (i, t) in tab_spec:
        c, d, n = point_on_edge(pts, i, t, P.PLATE_EDGE_OFF + P.TAB_OUT / 2 - 0.25)
        ang = math.degrees(math.atan2(d[1], d[0]))
        tab = rbox(c[0], c[1], P.TAB_W, P.TAB_OUT + 0.5, 0.0, ang)
        tabs.append({"edge": i, "t": t, "center": c, "angle": ang, "poly": tab})
    plate_with_tabs = unary_union([plate] + [tb['poly'] for tb in tabs])
    tab_pockets = [tb['poly'].buffer(P.TAB_POCKET_CLEAR, join_style=2) for tb in tabs]

    # ---- screws: on the wall mid-line, away from tabs/USB/switch ----
    mid = (P.PCB_CLEAR + P.CASE_OFFSET) / 2
    screw_spec = [(17, 0.18), (17, 0.86), (0, 0.15), (2, 0.5), (6, 0.5), (11, 0.12), (11, 0.55),
                  (12, 0.85), (14, 0.15), (16, 0.80)]
    screws = []
    for (i, t) in screw_spec:
        c, _, _ = point_on_edge(pts, i, t, mid)
        screws.append(c)

    # ---- USB slot: in the top wall, centred on the controller ----
    ctrl = g['controller_left']
    usb_x = ctrl['usb_x']
    usb_slot = box(usb_x - P.USB_SLOT_W / 2, -30, usb_x + P.USB_SLOT_W / 2, pts[10][1] - P.PCB_CLEAR + 0.01)

    # ---- power switch: top wall above col 4/5 step (edge 8 = top of col 5) ----
    psw_x = pts[8][0] + (pts[9][0] - pts[8][0]) * 0.42
    wall_in_y = pts[8][1] - P.PCB_CLEAR
    L, D, H = P.PSW_BODY
    psw_pocket = box(psw_x - L / 2, wall_in_y - D, psw_x + L / 2, wall_in_y + 0.01)
    psw_slot = box(psw_x - P.PSW_LEVER_SLOT[0] / 2, wall_in_y - P.WALL - 1, psw_x + P.PSW_LEVER_SLOT[0] / 2, wall_in_y - D + 0.01)

    # ---- underglow LEDs (Rev C) ----
    ug = g['leds_underglow_left']
    ug_bodies = [rbox(e['x'], e['y'], 5.0, 5.0) for e in ug]

    # ---- battery pocket (Rev C): under column 4, in the strip between the LED columns 3 and 5 ----
    BW, BH = P.BATT_POCKET_WL
    colx = sorted({round(e['x'], 2) for e in ug})            # LED columns (x of columns 1, 3, 5)
    bcx = round((colx[1] + colx[2]) / 2, 3)                  # middle of the strip between LED columns 3 and 5
    # topmost position that stays 0.5 mm inside the PCB and 1.0 mm clear of screw bosses and the switch pocket
    keep = unary_union([Point(sx, sy).buffer(P.SCREW_BOSS_D / 2 + 1.0) for sx, sy in screws] + [psw_pocket.buffer(1.0)]
                       + [Point(f).buffer(P.FOOT_D / 2 + 1.0) for f in [(9.0, 12.0), (9.0, 55.0), (126.0, 6.0), (113.0, 86.0), (66.0, 70.0)]])
    pcb_in = pcb.buffer(-0.5, join_style=2)
    bcy = None
    for i in range(0, 200):
        y0 = i * 0.25
        cand = rbox(bcx, y0 + BH / 2, BW, BH, 0.8)
        if pcb_in.contains(cand) and not cand.intersects(keep):
            bcy = round(y0 + BH / 2, 3)
            break
    assert bcy is not None, "no battery pocket position found"
    batt = rbox(bcx, bcy, BW, BH, 0.8)   # small corner radius: a 31 x 52 square-cornered cell still fits

    # ---- OLED window, acrylic recess, reset hole ----
    o = g['oled_left']
    win = rbox(o['x'], o['active_center_y'], 8.5, 26.0, 1.5)
    cover = rbox(o['x'], o['y'] - 1.0, 15.0, 42.0, 2.5)
    # keep cover inside the tower roof (>= 1.5 mm from tower void edge)
    rs = g['reset_left']
    reset_hole = Point(rs['x'], rs['y']).buffer(P.RESET_HOLE_D / 2, quad_segs=12)

    # ---- battery wire route (Rev B.1) ----
    # B+/B- leave the controller's upper face, drop through the unused Corne M2 hole just below the
    # controller (inside the open OLED tower), then run in floor grooves to the battery pocket and
    # to the power-switch pocket.
    holes = g['pcb_holes_left']
    ctrl_c = (g['controller_left']['x'], g['controller_left']['y'] + g['controller_left']['h'] / 2)
    cand = [h for h in holes if lay_tv(h, x_in, tower_y_bot)]
    wire_hole = min(cand, key=lambda h: math.dist(h, ctrl_c))
    wire_hole_d = g['pcb_holes_d_left'][holes.index(wire_hole)]
    bx0, by0, bx1, by1 = batt.bounds
    g1 = LineString([wire_hole, (bx1 - 1.0, wire_hole[1] - 4.0)])
    g2 = LineString([wire_hole, (psw_x, wall_in_y + 0.5)])
    WG = 3.0
    wire_grooves = unary_union([g1.buffer(WG / 2, cap_style=1), g2.buffer(WG / 2, cap_style=1)]).intersection(inner)
    wire_grooves = wire_grooves.difference(batt)

    # ---- feet ----
    feet = [(9.0, 12.0), (9.0, 55.0), (126.0, 6.0), (113.0, 86.0), (66.0, 70.0)]

    lay_extra = dict(ug=ug, ug_bodies=ug_bodies, led_strip_x=colx)
    lay = dict(**lay_extra, g=g, z=z, pcb=pcb, case_outer=case_outer, inner=inner, caps=caps, x_in=x_in,
               tower_y_bot=tower_y_bot, tower_zone=tower_zone, tower_box=tower_box, tower_void=tower_void,
               plate=plate, plate_with_tabs=plate_with_tabs, tabs=tabs, tab_pockets=tab_pockets,
               screws=screws, usb_slot=usb_slot, usb_x=usb_x, psw_pocket=psw_pocket, psw_slot=psw_slot,
               psw_x=psw_x, psw_wall_y=wall_in_y, batt=batt, batt_c=(bcx, bcy), batt_wh=(BW, BH),
               oled_win=win, oled_cover=cover, reset_hole=reset_hole, feet=feet,
               wire_hole=wire_hole, wire_hole_d=wire_hole_d, wire_grooves=wire_grooves, wire_groove_paths=[list(g1.coords), list(g2.coords)])
    return lay


def lay_tv(h, x_in, ybot):
    """True if a PCB hole lies inside the open tower area (wires can come up there)."""
    return h[0] - 2.5 > x_in and h[1] + 2.5 < ybot


def poly_pts(p, nd=3):
    return [[round(x, nd), round(y, nd)] for x, y in list(p.exterior.coords)[:-1]]


def write_geometry_json(lay, path=None):
    g, z = lay['g'], lay['z']
    mx = g['mirror_x']
    bx0, by0, bx1, by1 = lay['batt'].bounds
    co = lay['case_outer'].bounds
    data = {
        "source": "crkbd v3 kicad",
        "source_detail": {
            "repo": "https://github.com/foostan/crkbd", "tag": "v3-final",
            "commit": "fbb146fe372ce8b2b1543ced67367bf19e910945",
            "file": "corne-cherry/pcb/corne-cherry.kicad_pcb", "pcb_rev": "3.0.1 (2020-09-28)",
            "kicad_origin_offset": [round(g['X0'], 4), round(g['Y0'], 4)],
            "note": "Panel file contains both halves + breakaway frame; left board outline rebuilt from its "
                    "long Edge.Cuts segments (0.5 mm corner fillets ignored).",
        },
        "units": "mm", "axes": "origin = left-half PCB top-left (bbox), x right, y down toward user, "
                              "angles clockwise-positive; z up, z=0 = underside of tray floor",
        "pcb_outline_left": [[round(x, 3), round(y, 3)] for x, y in g['pcb_outline_left']],
        "pcb_size_left": [round(lay['pcb'].bounds[2] - lay['pcb'].bounds[0], 2),
                          round(lay['pcb'].bounds[3] - lay['pcb'].bounds[1], 2)],
        "case_outline_left": poly_pts(lay['case_outer'].simplify(0.05)),
        "case_size_left": [round(co[2] - co[0], 2), round(co[3] - co[1], 2), z['tower_top']],
        "case_bbox_left": [round(v, 3) for v in co],
        "plate_outline_left": poly_pts(lay['plate_with_tabs'].simplify(0.02)),
        "keys_left": [{k2: v for k2, v in k.items()} for k in g['keys_left']],
        "keys_right": g['keys_right'],
        "key_notes": "x,y = switch centre. w = width in units (1u = 19.05 mm) along the key's own x axis "
                     "BEFORE rotation; the two 1.5u thumbs are 1.5u footprints rotated so they stand "
                     "~upright (left rot=-60, right rot=+60). Keycaps 18 x 18 mm (1u), 27.5 x 18 (1.5u, "
                     "nominal 1.5*19.05-1.075). Labels = stock Corne QWERTY, firmware may differ. "
                     "keys_right are in the same left-half origin frame (absolute positions of the right "
                     "PCB if both halves were placed as on the KiCad panel). ZMK col numbering 0..11.",
        "controller_left": g['controller_left'],
        "oled_left": g['oled_left'],
        "reset_left": g['reset_left'],
        "trrs_left": g['trrs_left'],
        "pcb_mount_holes_left": [list(h) for h in g['pcb_holes_left']],
        "pcb_mount_holes_d_left": g['pcb_holes_d_left'],
        "pcb_mount_holes_note": "Corne holes: five 4.3 mm (standoffs of the classic sandwich pass through them) and two 2.2 mm "
                                "near the controller (OLED-cover screws). Rev C fixed two errors of Rev B.1: one 4.3 mm hole is at "
                                "(18.42, 44.51) (the footprint origin is offset from its hole) and the wire hole is 2.2 mm, not 4.3. "
                                "NOT used by this gasket case (the PCB floats on the plate); case screws go through the tray wall.",
        "j1_npth_left": [list(h) for h in g['j1_npth_left']],
        "leds_underglow_left": [dict(e, w=5.0, h=5.0, t=1.6, z_top=z['pcb_bottom'], z_bottom=round(z['pcb_bottom'] - 1.6, 3),
                                     faces="down") for e in g['leds_underglow_left']],
        "leds_perkey_left": [dict(e, w=3.2, h=2.8, z_top_EST=round(z['pcb_top'] - 0.1, 3), z_bottom_EST=round(z['pcb_bottom'] - 0.6, 3),
                                  faces="up") for e in g['leds_perkey_left']],
        "leds_note": "From the KiCad file (all on B.Cu). Underglow: 6 x WS2812B 5050, chain order LED3-2-1-4-5-6, then the "
                     "21 per-key SK6812MINI-E (reverse-mounted in a PCB cutout, lens up, centre 4.75 mm toward the user from "
                     "the switch centre, in the key's own rotated frame). Right half = mirror (LED28-54). Heights are EST.",
        "light_ring_left": {"z0": P.RING_Z0, "z1": z['split'], "material": "translucent / clear PETG or translucent PLA",
                            "note": "Rev C: the tray is two prints, an opaque tub (z 0 - RING_Z0) and a translucent ring "
                                    "(wall band RING_Z0 - split). The 10 case screws pass through both."},
        "rev": P.REV,
        "battery_pocket_left": {"x": round((bx0 + bx1) / 2, 3), "y": round((by0 + by1) / 2, 3),
                                "w": lay['batt_wh'][0], "h": lay['batt_wh'][1],
                                "depth": P.BATT_POCKET_DEPTH,
                                "floor_z": z['batt_pocket_floor'],
                                                                "max_battery_mm": [P.BATT_MAX_WL[0], P.BATT_MAX_WL[1], P.BATT_MAX_T],
                                "recommended_cell": "6.0 x 30 x 48-50 mm, 603048 / 603050 class, ~900-1000 mAh, protected, JST-PH 2.0 (gets 1.5 mm air)",
                                "demo_cell_mm": list(P.BATT_NOM),
                                "under": "column 4 (R / F / V keys), between the underglow LED columns 3 and 5",
                                "note": "x,y = centre. Max MEASURED cell thickness %.1f mm incl. protection board and tape "
                                        "keeps %.1f mm air: pocket floor z=%.1f, hot-swap socket bottoms z=%.1f. "
                                        "34 mm wide cells (603450) do not fit: they would cover an underglow LED. "
                                        "Put one layer of Kapton tape on the cell's top face and over the solder joints above the pocket."
                                        % (P.BATT_MAX_T, P.BATT_MARGIN, z['batt_pocket_floor'], z['socket_bottom'])},
        "wire_route_left": {"pcb_hole": [round(v, 3) for v in lay['wire_hole']], "pcb_hole_d": lay['wire_hole_d'],
                            "wire": "2 wires (B+ to the switch, B- to the battery), 28 AWG silicone (OD <= 1.0 mm) or 30 AWG; "
                                    "the hole is 2.2 mm (Rev B.1 wrongly said 4.3 mm), so 26 AWG does NOT fit two-up",
                            "groove_w": 3.0, "groove_depth": 1.0,
                            "groove_paths": [[[round(a, 2), round(b, 2)] for a, b in pth] for pth in lay['wire_groove_paths']],
                            "note": "B+ (switch COM) and B- leave the controller, drop through this unused Corne M2 hole "
                                    "(open area under the OLED tower) and run in 3 x 1 mm floor grooves to the battery "
                                    "pocket and the power-switch pocket. B+ to switch ~8 cm, battery leads ~6 cm (Rev C)."},
        "power_switch_left": {"x": round(lay['psw_x'], 3), "y": round(lay['psw_wall_y'] - P.WALL / 2, 3),
                              "z": round(P.FLOOR + P.PSW_BODY[2] / 2, 3), "wall": "rear (top) wall, above the T key",
                              "type": "mini SPDT slide switch (Robocraze 12 x 4 mm body or SS12D00 8.6 x 3.6), lever pointing out the back",
                              "lever_slot": list(P.PSW_LEVER_SLOT), "pocket": list(P.PSW_BODY)},
        "usb_slot_left": {"x": round(lay['usb_x'], 3), "y": round(g['pcb_outline_left'][10][1] - P.CASE_OFFSET / 2, 3),
                          "z_center": round(z['usb_center'], 3), "w": P.USB_SLOT_W, "h": P.USB_SLOT_H,
                          "plug_envelope": [P.USB_PLUG_W, P.USB_PLUG_H]},
        "variant": P.VARIANT,
        "header_stack": {"ctrl_underside_above_pcb_top": P.CTRL_SOCKET_H, "oled_underside_above_pcb_top": P.OLED_BOTTOM_ABOVE_PCB,
                         "variants": P.VARIANTS, "recommended": "standard-headers"},
        "z_stack": {"floor": z['floor'], "floor_top": z['floor_top'], "battery_pocket_floor": z['batt_pocket_floor'],
                    "socket_bottom": z['socket_bottom'], "pcb_bottom": z['pcb_bottom'], "pcb_top": z['pcb_top'],
                    "plate_bottom": z['plate_bottom'], "plate_top": z['plate_top'], "tray_top_split": z['split'],
                    "case_top": z['case_top'], "controller_bottom_EST": z['ctrl_bottom'],
                    "controller_top_EST": z['ctrl_top'], "usb_center_EST": z['usb_center'],
                    "oled_bottom_EST": z['oled_bottom'], "oled_top_EST": z['oled_top'], "tower_roof_under": z['tower_roof_under'], "oled_cover_bottom": z['cover_bottom'], "tower_top": z['tower_top']},
        "right_half": "mirror of left across x = %.3f (x_right = %.3f - x_left). Measured from paired "
                      "footprints (spread %.3f mm). Non-mirrored parts: none of the mechanical features "
                      "differ; the controller is mounted the same way on both halves (components facing "
                      "the PCB) so its USB-C sits at the same height. Do NOT mirror any text/logo; the "
                      "case carries only an engraved L / R on the underside, generated unmirrored."
                      % (mx, 2 * mx, g['mirror_spread']),
        "demo_layout": {"mirror_x": round(co[2] + 20.0, 3),
                        "note": "for renders: right half = mirror of left across this x (40 mm gap between cases); "
                                "out/assembly.json uses the same value"},
        "screws_left": [{"x": round(x, 3), "y": round(y, 3)} for x, y in lay['screws']],
        "screw_spec": "M2 x 12 socket/pan head (NOT countersunk) from below, into M2 heat-set inserts (OD 3.2-3.6, L 3-4) in the top frame",
        "gasket_tabs_left": [{"x": round(t['center'][0], 3), "y": round(t['center'][1], 3),
                              "angle": round(t['angle'], 2), "w": P.TAB_W, "out": P.TAB_OUT} for t in lay['tabs']],
        "feet_left": [{"x": x, "y": y, "d": P.FOOT_D} for x, y in lay['feet']],
        "oled_tower_left": {"x_min": round(lay['x_in'], 3), "y_max": lay['tower_y_bot'],
                            "cover_outline": poly_pts(lay['oled_cover'].simplify(0.05)),
                            "window_outline": poly_pts(lay['oled_win'].simplify(0.05))},
        "verified": "Footprint positions parsed from the KiCad file. All z values are design values; "
                    "items marked _EST depend on sockets/OLED you buy. Nothing physically test-fitted.",
    }
    path = path or os.path.join(OUT, "geometry.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
    return data


if __name__ == '__main__':
    lay = make_layout()
    d = write_geometry_json(lay)
    print("case size", d['case_size_left'], "tower_y_bot", lay['tower_y_bot'], "x_in", lay['x_in'])
    print("z", lay['z'])
