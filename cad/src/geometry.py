"""Extract Corne Cherry v3 geometry from the KiCad file and derive the case plan.

All output coordinates: mm, origin = left-half PCB top-left (bounding box), x right,
y DOWN toward the user, angles clockwise-positive (y-down screen sense).
KiCad uses the same axes but counter-clockwise-positive angles, so rot = -kicad_rot.
"""
import math, os, sys
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import params as P
from kicad_parse import load

LEFT_MAX_X = 148.0  # KiCad x that separates the two halves on the panel


def _isect(l1, l2):
    (x1, y1), (x2, y2) = l1
    (x3, y3), (x4, y4) = l2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-12:
        raise ValueError("parallel")
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)


def pcb_outline_kicad(edges):
    """Left PCB outline with sharp corners (KiCad coords).

    The panel has breakaway tabs and 0.5 mm corner fillets drawn as short lines, so
    instead of chaining we take the long Edge.Cuts segments of the left board (in order,
    clockwise on screen) and intersect neighbours.  Every segment below is matched against
    the file so a changed file fails loudly.
    """
    want = [  # approximate (start, end) of each long edge, KiCad coords
        ((11.69, 26.77), (48.69, 26.77)),
        ((49.19, 22.52), (49.19, 26.27)),
        ((49.69, 22.02), (55.82, 22.02)),
        ((68.19, 20.27), (68.19, 21.52)),
        ((68.69, 19.77), (85.69, 19.77)),
        ((86.19, 20.27), (86.19, 21.52)),
        ((86.69, 22.02), (93.73, 22.02)),
        ((105.19, 22.52), (105.19, 24.02)),
        ((105.69, 24.52), (123.69, 24.52)),
        ((124.19, 25.02), (124.19, 26.27)),
        ((124.69, 26.77), (144.44, 26.77)),
        ((144.94, 27.27), (144.94, 86.74)),
        ((144.71, 87.62), (131.49, 110.55)),
        ((129.56, 110.93), (115.27, 102.67)),
        ((114.61, 102.54), (77.94, 97.77)),
        ((77.59, 97.62), (67.04, 83.17)),
        ((66.69, 83.02), (60.56, 83.02)),
        ((11.19, 82.52), (11.19, 27.27)),
    ]
    segs = [(e['s'], e['e']) for e in edges if e['kind'] == 'gr_line']
    lines = []
    for a, b in want:
        best = None
        for s, e in segs:
            for (p, q) in ((s, e), (e, s)):
                d = math.dist(p, a) + math.dist(q, b)
                if best is None or d < best[0]:
                    best = (d, (p, q))
        if best[0] > 0.2:
            raise RuntimeError(f"edge {a}->{b} not found in PCB file (err {best[0]:.3f})")
        lines.append(best[1])
    pts = [_isect(lines[i - 1], lines[i]) for i in range(len(lines))]
    return pts


def kicad_xform(fp, lx, ly):
    th = math.radians(fp['rot'])
    return (fp['x'] + lx * math.cos(th) + ly * math.sin(th),
            fp['y'] - lx * math.sin(th) + ly * math.cos(th))


LABELS_L = [["TAB", "Q", "W", "E", "R", "T"],
            ["CTRL", "A", "S", "D", "F", "G"],
            ["SHIFT", "Z", "X", "C", "V", "B"]]
THUMBS_L = ["GUI", "LOWER", "SPACE"]
LABELS_R = [["Y", "U", "I", "O", "P", "BSPC"],
            ["H", "J", "K", "L", ";", "'"],
            ["N", "M", ",", ".", "/", "ESC"]]
THUMBS_R = ["ENTER", "RAISE", "ALT"]


def build():
    fps, edges = load(os.path.join(ROOT, P.PCB_FILE))
    outline_k = pcb_outline_kicad(edges)
    X0 = min(p[0] for p in outline_k)
    Y0 = min(p[1] for p in outline_k)

    def L(x, y):
        return (round(x - X0, 4), round(y - Y0, 4))

    # mirror axis from paired footprints (left ProMicro / right ProMicro, outer keys, thumbs)
    by_ref = {f['ref']: f for f in fps}
    pairs = [("U1", "U2"), ("SW1", "SW22"), ("SW6", "SW27"), ("SW21", "SW42"), ("SW19", "SW40")]
    mids = [(by_ref[a]['x'] + by_ref[b]['x']) / 2 for a, b in pairs]
    mirror_k = sum(mids) / len(mids)
    mirror_spread = max(mids) - min(mids)
    mirror_x = mirror_k - X0  # in left-local coords: x_right = 2*mirror_x - x_left

    sw = [f for f in fps if f['lib'].startswith('kbd:CherryMX_Hotswap')]
    left_sw = [f for f in sw if f['x'] < LEFT_MAX_X]
    right_sw = [f for f in sw if f['x'] >= LEFT_MAX_X]

    def classify(fs, right):
        main = [f for f in fs if abs(f['rot']) < 1e-6 and f['y'] < 80]
        thumbs = [f for f in fs if f not in main]
        xs = sorted({round(f['x'], 1) for f in main})
        keys = []
        for f in main:
            col = xs.index(round(f['x'], 1))
            same = sorted([g for g in main if round(g['x'], 1) == round(f['x'], 1)], key=lambda g: g['y'])
            row = same.index(f)
            keys.append((f, row, col))
        thumbs = sorted(thumbs, key=lambda f: f['x'])
        for i, f in enumerate(thumbs):
            keys.append((f, 3, i))
        out = []
        for f, row, col in keys:
            w = 1.5 if '1.5u' in f['lib'] else 1.0
            x, y = L(f['x'], f['y'])
            if not right:
                c = col if row < 3 else 3 + col          # thumbs: col 3,4,5
                lab = LABELS_L[row][col] if row < 3 else THUMBS_L[col]
                kid = f"L_R{row}C{c}"
            else:
                c = 6 + col if row < 3 else 6 + col      # ZMK numbering, physical left->right
                lab = LABELS_R[row][col] if row < 3 else THUMBS_R[col]
                kid = f"R_R{row}C{c}"
            out.append({"id": kid, "row": row, "col": c, "x": x,
                        "y": y, "rot": round(-f['rot'], 3), "w": w, "h": 1.0, "label": lab,
                        "kicad_ref": f['ref']})
        out.sort(key=lambda k: (k['row'], k['col']))
        return out

    keys_left = classify(left_sw, False)
    keys_right = classify(right_sw, True)

    u1 = by_ref["U1"]
    cx, cy = L(u1['x'], u1['y'])
    # Fab outline of ProMicro_v3: x +-8.9, y -18.3..14.75, USB tab to -19.6
    ctrl = {"x": cx, "y": round(cy + (-18.3 + 14.75) / 2, 4), "rot": 0, "w": 17.8, "h": 33.05,
            "usb_edge": "top", "usb_x": cx, "usb_y_tip": round(cy - 19.6, 4),
            "footprint_origin": [cx, cy], "mount": "top side of PCB, components facing the PCB",
            "kicad_ref": "U1"}

    j2 = by_ref["J2"]
    pins = [kicad_xform(j2, p['at'][0], p['at'][1]) for p in j2['pads']]
    hx = sum(p[0] for p in pins) / 4
    hy = pins[0][1]
    # 0.91" module 38 x 12 mm (EST, check yours). Header row sits ~1.3 mm from the module's
    # short edge; module extends up (-y) over the controller.
    OL, OW = 38.0, 12.0
    oy_bot = hy + 1.3
    oled = {"x": round(hx - X0, 4), "y": round(oy_bot - OL / 2 - Y0, 4), "w": OW, "h": OL,
            "active_w": 5.6, "active_h": 22.4, "rot": 90,
            "active_center_y": round(oy_bot - 1.3 - 4.5 - 22.4 / 2 - Y0, 4),
            "header_pins": [list(L(*p)) for p in pins],
            "note": "w/h are along board x/y (module long axis is along y, header at the bottom/user end). "
                    "Module size 38x12 and active-area offset are typical, not measured."}

    rsw = by_ref["RSW1"]
    reset = {"x": L(rsw['x'], rsw['y'])[0], "y": L(rsw['x'], rsw['y'])[1], "kicad_ref": "RSW1",
             "note": "6x3.5 mm tact switch on top side; reach it through a 2.2 mm pin hole in the OLED tower"}
    j1 = by_ref["J1"]
    trrs_c = kicad_xform(j1, 0, 6.0)
    trrs = {"x": L(*trrs_c)[0], "y": L(*trrs_c)[1], "w": 11.75, "h": 5.8, "kicad_ref": "J1",
            "used": False, "note": "TRRS jack footprint; not fitted on the wireless build, wall is closed there"}

    # Rev C fix: use the PAD position (one footprint has its hole offset from its origin) and keep the drill size.
    # Five holes are 4.3 mm (the classic Corne standoff holes), two near the controller are 2.2 mm (OLED-cover screws).
    holes, holes_d = [], []
    for f in fps:
        if f['lib'] == 'kbd:M2_HOLE_v2' and f['x'] < LEFT_MAX_X:
            pad = f['pads'][0]
            holes.append(L(*kicad_xform(f, pad['at'][0], pad['at'][1])))
            holes_d.append(float(pad['drill'][0]))
    # unused TRRS footprint J1: its two unplated 1.2 mm locating holes (free for one thin wire each)
    j1_npth = [L(*kicad_xform(j1, p['at'][0], p['at'][1])) for p in j1['pads'] if p['type'] == 'np_thru_hole']

    # RGB LEDs (all on B.Cu). Underglow WS2812B 5050 (body 5.0 x 5.0 x ~1.6, shines DOWN) and per-key
    # SK6812MINI-E (reverse-mounted in a 3.6 x 3.1 PCB cutout, shines UP through the switch).
    def led_list(prefix_lib):
        out = []
        for f in fps:
            if f['x'] < LEFT_MAX_X and f['lib'].startswith(prefix_lib):
                x, y = L(f['x'], f['y'])
                out.append({"ref": f['ref'], "x": x, "y": y, "rot": round(-f['rot'], 3)})
        return out
    ug = led_list('LED_SMD:LED_WS2812B')
    pk = led_list('kbd:YS-SK6812MINI-E')
    # attach the nearest switch id to each per-key LED
    for e in pk:
        k = min(keys_left, key=lambda k: math.dist((k['x'], k['y']), (e['x'], e['y'])))
        e['key'] = k['id']
        e['offset_from_switch'] = [round(e['x'] - k['x'], 3), round(e['y'] - k['y'], 3)]
    ug.sort(key=lambda e: int(e['ref'][3:]))
    pk.sort(key=lambda e: int(e['ref'][3:]))

    pcb_left = [L(*p) for p in outline_k]
    return {
        "X0": X0, "Y0": Y0, "mirror_x": mirror_x, "mirror_spread": mirror_spread,
        "pcb_outline_left": pcb_left, "keys_left": keys_left, "keys_right": keys_right,
        "controller_left": ctrl, "oled_left": oled, "reset_left": reset, "trrs_left": trrs,
        "pcb_holes_left": holes, "pcb_holes_d_left": holes_d, "j1_npth_left": j1_npth,
        "leds_underglow_left": ug, "leds_perkey_left": pk,
    }


# ---------------- derived plan geometry ----------------

def z_stack():
    z = {}
    z['floor'] = 0.0
    z['floor_top'] = P.FLOOR
    z['batt_pocket_floor'] = P.FLOOR - P.BATT_POCKET_DEPTH
    z['batt_top_max'] = z['batt_pocket_floor'] + P.BATT_MAX_T
    z['socket_bottom'] = z['batt_top_max'] + P.BATT_MARGIN
    z['pcb_bottom'] = z['socket_bottom'] + P.SOCKET_BELOW
    z['pcb_top'] = z['pcb_bottom'] + P.PCB_T
    z['plate_top'] = z['pcb_top'] + P.PLATE_TO_PCB
    z['plate_bottom'] = z['plate_top'] - P.PLATE_T
    z['split'] = z['plate_bottom'] - P.GASKET_COMP          # tray top / frame bottom
    z['tab_pocket_top'] = z['plate_top'] + P.GASKET_COMP
    z['case_top'] = z['plate_top'] + P.FRAME_ABOVE_PLATE
    z['ctrl_bottom'] = z['pcb_top'] + P.CTRL_SOCKET_H
    z['ctrl_top'] = z['ctrl_bottom'] + P.CTRL_BOARD_T
    z['usb_bottom'] = z['ctrl_bottom'] - P.USBC_H
    z['usb_center'] = (z['usb_bottom'] + z['ctrl_bottom']) / 2
    z['oled_bottom'] = z['pcb_top'] + P.OLED_BOTTOM_ABOVE_PCB
    z['oled_top'] = z['oled_bottom'] + P.OLED_MODULE_T
    z['tower_roof_under'] = z['oled_top'] + P.OLED_AIR
    z['cover_bottom'] = z['tower_roof_under'] + P.TOWER_LEDGE
    z['tower_top'] = z['cover_bottom'] + P.OLED_COVER_T
    return {k: round(v, 3) for k, v in z.items()}


def keycap_poly(k, size=18.0):
    u = 19.05
    w = (k['w'] - 1) * u + size
    b = box(-w / 2, -size / 2, w / 2, size / 2)
    b = affinity.rotate(b, k['rot'], origin=(0, 0))  # shapely ccw in y-up == cw in y-down
    return affinity.translate(b, k['x'], k['y'])


def switch_cut_poly(k, size=P.SW_CUT):
    b = box(-size / 2, -size / 2, size / 2, size / 2)
    b = affinity.rotate(b, k['rot'], origin=(0, 0))
    return affinity.translate(b, k['x'], k['y'])


def plan(g):
    """Return shapely polygons for the left half."""
    pcb = Polygon(g['pcb_outline_left'])
    r = P.CONCAVE_R
    case_outer = pcb.buffer(P.CASE_OFFSET + r, join_style=1, quad_segs=16).buffer(-r, join_style=1, quad_segs=16)
    inner = pcb.buffer(P.PCB_CLEAR, join_style=2)
    ctrl = g['controller_left']
    # OLED tower: controller column, from the top edge down to above the 1.5u thumb key
    x_in = max(k['x'] + 9.0 for k in g['keys_left'] if k['row'] < 3) + P.PCB_CLEAR  # right edge of col 5 caps + clear
    # lowest y the tower may reach: 1.0 mm above the 1.5u thumb keycap (and its plate cut)
    thumb = [k for k in g['keys_left'] if k['w'] > 1.2][0]
    cap = keycap_poly(thumb)
    probe = box(x_in, -50, 500, 500).intersection(cap)
    tower_y_bot = round(probe.bounds[1] - 1.0, 2)
    g['tower_y_bot'] = tower_y_bot
    tower_inner = box(x_in + 1.4, -50, 500, tower_y_bot)  # +1.4 = tower inner skirt wall
    tower_zone = box(x_in, -50, 500, tower_y_bot + 1.6).intersection(case_outer)
    # plate: PCB + 0.5 minus the controller column
    plate = pcb.buffer(P.PLATE_EDGE_OFF, join_style=2).difference(box(x_in - P.PCB_CLEAR - 0.0 + 0.0, -50, 500, tower_y_bot + 1.6 + 0.6))
    plate = plate.buffer(-0.01).buffer(0.01, join_style=2)
    return {"pcb": pcb, "case_outer": case_outer, "inner": inner, "tower_zone": tower_zone,
            "tower_inner": tower_inner.intersection(inner), "plate": plate, "x_in": x_in}


def mirror_pts(pts, mx):
    return [(round(2 * mx - x, 4), y) for x, y in pts]


if __name__ == '__main__':
    g = build()
    import json
    print(json.dumps({k: v for k, v in g.items() if k not in ('keys_right',)}, indent=1)[:3000])
