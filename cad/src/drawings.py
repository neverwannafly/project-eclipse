"""1:1 paper fit templates (A4) and dimensioned drawings, as SVG (units = mm)."""
import json, math, os, sys, datetime
import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import params as P
from layout import make_layout, rbox
from geometry import keycap_poly, switch_cut_poly

ROOT = os.path.dirname(HERE)
OUT = os.environ.get("ECLIPSE_OUT", os.path.join(ROOT, "out", P.VARIANT))
DR = os.path.join(OUT, "drawings")

FONT = "Helvetica, Arial, sans-serif"
INK = "#1d1f24"; BLUE = "#1f5fbf"; GREY = "#8a8f98"; LIGHT = "#e9ecf1"; RED = "#c0392b"; GREEN = "#2e7d4f"; PURPLE = "#8e44c9"
ORANGE = "#d9822b"


class SVG:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.items = []
        self.defs = []

    def add(self, s):
        self.items.append(s)

    def path_poly(self, poly, tx, stroke=INK, sw=0.3, fill="none", dash=None, opacity=1.0):
        geoms = poly.geoms if hasattr(poly, 'geoms') else [poly]
        d = ""
        for g in geoms:
            for ring in [g.exterior] + list(g.interiors):
                pts = [tx(x, y) for x, y in ring.coords]
                d += "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + " Z "
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{sw}"{da} opacity="{opacity}"/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=0.25, dash=None, marker=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        mk = ""
        if marker == "both":
            mk = ' marker-start="url(#arr)" marker-end="url(#arr)"'
        elif marker == "end":
            mk = ' marker-end="url(#arr)"'
        self.add(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{stroke}" stroke-width="{sw}"{da}{mk}/>')

    def text(self, x, y, s, size=3.0, anchor="start", fill=INK, weight="normal", rot=0):
        tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f'<text x="{x:.3f}" y="{y:.3f}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
                 f'fill="{fill}" font-weight="{weight}"{tr}>{s}</text>')

    def rect(self, x, y, w, h, stroke=INK, sw=0.3, fill="none", rx=0):
        self.add(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def circle(self, x, y, r, stroke=INK, sw=0.3, fill="none"):
        self.add(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def save(self, path, title=""):
        hdr = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
               f'viewBox="0 0 {self.w} {self.h}">\n<title>{title}</title>\n'
               '<defs><marker id="arr" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="3.2" markerHeight="3.2" '
               f'orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="{BLUE}"/></marker>'
               '<pattern id="hatch" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
               f'<line x1="0" y1="0" x2="0" y2="1.6" stroke="{INK}" stroke-width="0.25"/></pattern>'
               + "".join(self.defs) + '</defs>\n'
               f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="white"/>\n')
        with open(path, "w") as f:
            f.write(hdr + "\n".join(self.items) + "\n</svg>\n")


def dim(svg, x1, y1, x2, y2, off, label, size=2.6, horiz=None):
    """Aligned dimension between two points with offset `off` (perpendicular)."""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    a = (x1 + nx * off, y1 + ny * off); b = (x2 + nx * off, y2 + ny * off)
    ext = 1.2 if off > 0 else -1.2
    svg.line(x1 + nx * 0.8 * np.sign(off), y1 + ny * 0.8 * np.sign(off), a[0] + nx * ext, a[1] + ny * ext, stroke=BLUE, sw=0.15)
    svg.line(x2 + nx * 0.8 * np.sign(off), y2 + ny * 0.8 * np.sign(off), b[0] + nx * ext, b[1] + ny * ext, stroke=BLUE, sw=0.15)
    svg.line(*a, *b, stroke=BLUE, sw=0.2, marker="both")
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 90 or ang < -90:
        ang += 180
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    svg.text(mx + nx * 1.0 * np.sign(off), my + ny * 1.0 * np.sign(off) + 0.9, label, size, "middle", BLUE, rot=ang)


def title_block(svg, x, y, w, title, sub, scale, sheet):
    h = 20
    svg.rect(x, y, w, h, sw=0.35)
    svg.line(x, y + 8, x + w, y + 8, sw=0.2)
    svg.line(x + w * 0.55, y + 8, x + w * 0.55, y + h, sw=0.2)
    svg.text(x + 2, y + 5.6, title, 4.0, weight="bold")
    svg.text(x + 2, y + 12, sub, 2.4)
    svg.text(x + 2, y + 17, "Project Eclipse 42 - Rev B  |  units: mm", 2.2, fill=GREY)
    svg.text(x + w * 0.55 + 2, y + 12, f"scale {scale}", 2.4)
    svg.text(x + w * 0.55 + 2, y + 17, f"{sheet}  |  {datetime.date.today().isoformat()}", 2.2, fill=GREY)


def mirror_poly(p, mx):
    return affinity.scale(p, -1, 1, origin=(mx, 0))


# ----------------------------------------------------------------------------- fit templates

def fit_template(lay, half, path):
    W, H = 297.0, 210.0
    svg = SVG(W, H)
    g = lay['g']; mx = g['mirror_x']
    co = lay['case_outer']
    feats = dict(case=co, pcb=lay['pcb'], plate=lay['plate_with_tabs'], batt=lay['batt'], tower=lay['tower_zone'],
                 usb=lay['usb_slot'].intersection(co), psw=lay['psw_pocket'], win=lay['oled_win'], cover=lay['oled_cover'])
    keys = g['keys_left']
    if half == "R":
        feats = {k: mirror_poly(v, mx) for k, v in feats.items()}
    b = feats['case'].bounds
    ox = (W - (b[2] - b[0])) / 2 - b[0]
    oy = 24 - b[1]
    tx = lambda x, y: (x + ox, y + oy)
    svg.text(12, 12, f"Corne Cherry v3 - {'LEFT' if half == 'L' else 'RIGHT'} half - 1:1 paper fit template", 5.0, weight="bold")
    svg.text(12, 18, "Print on A4 at 100% / 'Actual size' (NOT 'fit to page'). Check the 50 mm bar with a ruler before using.", 3.0)
    svg.path_poly(feats['case'], tx, stroke=INK, sw=0.45)
    svg.path_poly(feats['tower'], tx, stroke=GREY, sw=0.2, dash="1.2,0.8")
    svg.path_poly(feats['pcb'], tx, stroke=GREEN, sw=0.35)
    svg.path_poly(feats['batt'], tx, stroke=ORANGE, sw=0.3, dash="2,1")
    svg.path_poly(feats['usb'], tx, stroke=RED, sw=0.35)
    svg.path_poly(feats['psw'], tx, stroke=RED, sw=0.3)
    svg.path_poly(feats['cover'], tx, stroke=GREY, sw=0.25)
    svg.path_poly(feats['win'], tx, stroke=GREY, sw=0.25)
    for bdy in lay['ug_bodies']:   # Rev C: underglow LEDs (under the PCB)
        svg.path_poly(mirror_poly(bdy, mx) if half == "R" else bdy, tx, stroke=PURPLE, sw=0.3, fill="#efe3fb")
    for k in keys:
        kk = dict(k)
        if half == "R":
            kk['x'] = 2 * mx - k['x']; kk['rot'] = -k['rot']
        svg.path_poly(keycap_poly(kk), tx, stroke=GREY, sw=0.2, fill=LIGHT)
        svg.path_poly(switch_cut_poly(kk), tx, stroke=INK, sw=0.25)
        cx, cy = tx(kk['x'], kk['y'])
        svg.line(cx - 1.5, cy, cx + 1.5, cy, sw=0.15); svg.line(cx, cy - 1.5, cx, cy + 1.5, sw=0.15)
        lab = k['label'] if half == "L" else [kr for kr in g['keys_right'] if kr['row'] == k['row'] and kr['col'] == (11 - k['col'])][0]['label']
        svg.text(cx, cy + 5.2, lab, 2.2, "middle", GREY)
    for (x, y) in lay['screws']:
        if half == "R":
            x = 2 * mx - x
        X, Y = tx(x, y)
        svg.circle(X, Y, P.SCREW_CLEAR_D / 2, stroke=BLUE, sw=0.25)
        svg.circle(X, Y, P.SCREW_HEAD_D / 2, stroke=BLUE, sw=0.15)
    for (x, y) in lay['feet']:
        if half == "R":
            x = 2 * mx - x
        X, Y = tx(x, y)
        svg.circle(X, Y, P.FOOT_D / 2, stroke=GREY, sw=0.15)
    c = g['controller_left']
    cpoly = rbox(c['x'], c['y'], c['w'], c['h'])
    if half == "R":
        cpoly = mirror_poly(cpoly, mx)
    svg.path_poly(cpoly, tx, stroke=BLUE, sw=0.3, dash="1,0.6")
    cb = cpoly.centroid
    X, Y = tx(cb.x, cb.y)
    svg.text(X, Y + 12, "controller", 2.2, "middle", BLUE)
    ub = feats['usb'].bounds
    X, Y = tx((ub[0] + ub[2]) / 2, ub[1])
    svg.text(X, Y - 1.5, "USB-C", 2.4, "middle", RED, weight="bold")
    pb = feats['psw'].bounds
    X, Y = tx((pb[0] + pb[2]) / 2, pb[1])
    svg.text(X, Y - 1.5, "power switch", 2.2, "middle", RED)
    bb = feats['batt'].bounds
    X, Y = tx((bb[0] + bb[2]) / 2, bb[3])
    svg.text(X, Y - 1.5, "battery pocket (under PCB)", 2.2, "middle", ORANGE)
    svg.text(X, Y + 2.0, f"max cell {P.BATT_MAX_WL[0]:g} x {P.BATT_MAX_WL[1]:g} x {P.BATT_MAX_T:g}", 2.0, "middle", ORANGE)
    # scale bar + legend
    sx, sy = 14, H - 22
    svg.rect(sx, sy, 50, 3, fill=INK, sw=0.2)
    for i in range(0, 51, 10):
        svg.line(sx + i, sy - 1.2, sx + i, sy + 4.2, sw=0.2)
        svg.text(sx + i, sy - 2.0, str(i), 2.2, "middle")
    svg.text(sx + 25, sy + 8.2, "50 mm - measure this", 2.6, "middle", weight="bold")
    svg.rect(sx + 58, sy - 4, 10, 10, sw=0.25)
    svg.text(sx + 63, sy + 8.2, "10 x 10", 2.2, "middle")
    lx, ly = 100, H - 26
    leg = [(INK, "case outline (cut paper here to test desk footprint)"), (GREEN, "PCB outline"),
           (GREY, "18 mm keycaps  /  black: 14 mm switch holes"), (BLUE, "M2 screws (from below), controller"),
           (RED, "USB-C slot, power switch"), (ORANGE, "battery pocket (Rev C)"), (PURPLE, "underglow LEDs (keep uncovered)")]
    for i, (col, t) in enumerate(leg):
        yy = ly + i * 3.6
        svg.line(lx, yy - 0.8, lx + 6, yy - 0.8, stroke=col, sw=0.6)
        svg.text(lx + 8, yy, t, 2.4)
    svg.text(W - 12, H - 6, f"source: foostan/crkbd v3-final ({P.PCB_COMMIT[:10]}), Corne Cherry 3.0.1 - template is not a physical guarantee",
             1.9, "end", GREY)
    svg.text(W - 12, H - 22, "What you should see: a 1u switch fits the black squares,", 2.4, "end")
    svg.text(W - 12, H - 18.5, "and your hand rests comfortably on the grey keycaps.", 2.4, "end")
    svg.save(path, f"fit template {half}")


# ----------------------------------------------------------------------------- top view drawing

def top_drawing(lay, path):
    W, H = 420.0, 297.0   # A3 landscape, scale 1:1
    svg = SVG(W, H)
    g = lay['g']; z = lay['z']
    co = lay['case_outer']
    b = co.bounds
    K = 1.5
    ox = 38 - b[0] * K; oy = 52 - b[1] * K
    tx = lambda x, y: (x * K + ox, y * K + oy)
    T = lambda p: tx(*p)
    svg.text(20, 18, "Top view - LEFT half (right half is the mirror image)", 6, weight="bold")
    svg.text(20, 31, f"Variant: {P.VARIANT}  (controller underside {P.CTRL_SOCKET_H} mm, OLED underside {P.OLED_BOTTOM_ABOVE_PCB} mm above PCB top)", 3.0, fill=RED)
    svg.text(20, 25, "Scale 1.5:1 on A3 (dimensions are true mm). Use fit-L.svg for a 1:1 print. Origin (0,0) = top-left of the PCB bounding box; x to the right, y toward you.", 3.0, fill=GREY)
    svg.path_poly(co, tx, sw=0.5, fill="#f6f7f9")
    svg.path_poly(lay['tower_zone'], tx, stroke=INK, sw=0.3, fill="#eef0f4")
    svg.path_poly(lay['inner'].difference(lay['tower_zone']), tx, stroke=INK, sw=0.3, fill="white")
    svg.path_poly(lay['pcb'], tx, stroke=GREEN, sw=0.25, dash="2,1")
    svg.path_poly(lay['plate_with_tabs'], tx, stroke=GREY, sw=0.25)
    for k in g['keys_left']:
        svg.path_poly(switch_cut_poly(k), tx, stroke=INK, sw=0.25)
        X, Y = tx(k['x'], k['y'])
        svg.line(X - 2, Y, X + 2, Y, sw=0.12, stroke=GREY); svg.line(X, Y - 2, X, Y + 2, sw=0.12, stroke=GREY)
        svg.text(X, Y + 1.0, k['label'], 2.3, "middle", GREY)
    svg.path_poly(lay['oled_cover'], tx, stroke=INK, sw=0.25)
    svg.path_poly(lay['oled_win'], tx, stroke=INK, sw=0.25, fill="#d8dde6")
    svg.path_poly(lay['reset_hole'], tx, stroke=INK, sw=0.25)
    svg.path_poly(lay['usb_slot'].intersection(co), tx, stroke=RED, sw=0.35, fill="#f9e1de")
    svg.path_poly(lay['psw_pocket'].union(lay['psw_slot']).intersection(co), tx, stroke=RED, sw=0.3, fill="#f9e1de")
    svg.path_poly(lay['batt'], tx, stroke=ORANGE, sw=0.3, dash="2,1")
    for bdy in lay['ug_bodies']:
        svg.path_poly(bdy, tx, stroke=PURPLE, sw=0.3, fill="#efe3fb")
    for t in lay['tabs']:
        svg.path_poly(t['poly'], tx, stroke=ORANGE, sw=0.25, fill="#fbe7cf")
    for i, (x, y) in enumerate(lay['screws']):
        X, Y = tx(x, y)
        svg.circle(X, Y, P.INSERT_HOLE_D / 2 * K, stroke=BLUE, sw=0.3)
        svg.line(X - 2.5, Y, X + 2.5, Y, stroke=BLUE, sw=0.12); svg.line(X, Y - 2.5, X, Y + 2.5, stroke=BLUE, sw=0.12)
        svg.text(X + 2.2, Y - 2.2, f"S{i + 1}", 2.4, fill=BLUE, weight="bold")
    # overall dimensions
    dim(svg, *tx(b[0], b[3]), *tx(b[2], b[3]), 10, f"{b[2] - b[0]:.1f}  (case width)")
    dim(svg, *tx(b[0], b[1]), *tx(b[0], b[3]), 12, f"{b[3] - b[1]:.1f}  (case depth)")
    pb = lay['pcb'].bounds
    dim(svg, *tx(pb[0], b[1]), *tx(pb[2], b[1]), -8, f"{pb[2] - pb[0]:.2f}  (PCB width)")
    # key pitch + stagger
    k00 = [k for k in g['keys_left'] if k['id'] == 'L_R0C0'][0]
    k01 = [k for k in g['keys_left'] if k['id'] == 'L_R0C1'][0]
    k10 = [k for k in g['keys_left'] if k['id'] == 'L_R1C0'][0]
    dim(svg, *tx(k00['x'], k00['y']), *tx(k01['x'], k01['y']), -9, f"{k01['x'] - k00['x']:.2f} pitch")
    dim(svg, *tx(k00['x'], k00['y']), *tx(k10['x'], k10['y']), 9, f"{k10['y'] - k00['y']:.2f}")
    svg.text(*tx(-6, 122), "Column stagger (y of row 0 centre): " + "  ".join(
        f"c{k['col']}={k['y']:.2f}" for k in g['keys_left'] if k['row'] == 0), 2.6, fill=BLUE)
    # side tables
    tx0, ty0 = 285, 50
    svg.text(tx0, ty0, "Screws (M2 x 12 from below into heat-set inserts in the frame)", 3.2, weight="bold")
    for i, (x, y) in enumerate(lay['screws']):
        svg.text(tx0, ty0 + 6 + i * 4.2, f"S{i + 1}", 2.8, fill=BLUE, weight="bold")
        svg.text(tx0 + 10, ty0 + 6 + i * 4.2, f"x = {x:7.2f}   y = {y:7.2f}", 2.8)
    yy = ty0 + 12 + len(lay['screws']) * 4.2
    c = g['controller_left']; o = g['oled_left']
    rows = [
        ("Case per half", f"{b[2] - b[0]:.1f} x {b[3] - b[1]:.1f} mm, {z['case_top']:.1f} mm tall at the rim, {z['tower_top']:.1f} mm at the OLED tower"),
        ("Wall", f"{P.WALL:.1f} mm; inner face {P.PCB_CLEAR:.1f} mm outside the PCB edge"),
        ("USB-C slot", f"{P.USB_SLOT_W} x {P.USB_SLOT_H} mm, centre x = {lay['usb_x']:.2f}, z = {z['usb_center']:.2f}"),
        ("Controller", f"centre ({c['x']:.2f}, {c['y']:.2f}), 17.8 x 33.05, USB end at y = {c['usb_y_tip']:.2f}"),
        ("OLED window", f"8.5 x 26 mm over the active area; acrylic 15 x 42 x {P.OLED_COVER_T} mm"),
        ("Reset hole", f"d {P.RESET_HOLE_D} mm at ({g['reset_left']['x']:.2f}, {g['reset_left']['y']:.2f}) - use a paperclip"),
        ("Power switch", f"pocket {P.PSW_BODY[0]} x {P.PSW_BODY[1]} x {P.PSW_BODY[2]}, lever slot {P.PSW_LEVER_SLOT[0]} x {P.PSW_LEVER_SLOT[1]} at x = {lay['psw_x']:.2f}"),
        ("Battery pocket", f"{lay['batt_wh'][0]:g} x {lay['batt_wh'][1]:g} x {P.BATT_POCKET_DEPTH} deep, centre ({lay['batt_c'][0]:.1f}, {lay['batt_c'][1]:.1f}); cell max {P.BATT_MAX_WL[0]:g} x {P.BATT_MAX_WL[1]:g} x {P.BATT_MAX_T}"),
        ("Underglow LEDs", "6 x WS2812B under the PCB (purple); the battery stays >= 0.5 mm off them"),
        ("Light ring", f"tray printed as tub (z 0-{P.RING_Z0}) + translucent ring (z {P.RING_Z0}-{z['split']})"),
        ("Gasket tabs", f"{len(lay['tabs'])} tabs, {P.TAB_W:.0f} mm wide, {P.TAB_OUT} mm out (orange)"),
        ("Plate", f"{P.PLATE_T} mm, {P.SW_CUT} mm square switch holes"),
        ("Rubber feet", f"{len(lay['feet'])} recesses d {P.FOOT_D} x {P.FOOT_DEPTH} deep (bottom)"),
    ]
    for i, (k_, v) in enumerate(rows):
        svg.text(tx0, yy + i * 4.6, k_, 2.8, weight="bold")
        svg.text(tx0 + 25, yy + i * 4.6, v, 2.3)
    # legend
    ly = yy + len(rows) * 4.6 + 6
    for i, (col, t) in enumerate([(INK, "case outline / frame opening"), (GREEN, "PCB outline (dashed)"),
                                   (GREY, "plate outline"), (ORANGE, "gasket tabs, battery pocket"),
                                   (RED, "USB-C slot, power switch"), (BLUE, "screws / dimensions")]):
        svg.line(tx0, ly + i * 4 - 0.9, tx0 + 7, ly + i * 4 - 0.9, stroke=col, sw=0.7)
        svg.text(tx0 + 9, ly + i * 4, t, 2.6)
    title_block(svg, W - 150, H - 30, 135, "Case top view - left (Rev C)", "tray + ring + frame + plate, Corne Cherry v3.0.1", "1.5:1 (A3)", "sheet 1/3")
    svg.save(path, "top view")


# ----------------------------------------------------------------------------- sections

def section_polys(mesh, axis, value):
    """Cross-section of a watertight mesh by plane axis=value (CAD axes); returns shapely in (u, z)."""
    normal = np.zeros(3); normal[axis] = 1
    origin = np.zeros(3); origin[axis] = value
    segs = trimesh.intersections.mesh_plane(mesh, normal, origin)
    if len(segs) == 0:
        return None
    if axis == 0:   # u = screen y = -Y
        lines = [LineString([(-s[0][1], s[0][2]), (-s[1][1], s[1][2])]) for s in segs]
    else:           # u = X
        lines = [LineString([(s[0][0], s[0][2]), (s[1][0], s[1][2])]) for s in segs]
    from shapely import set_precision
    merged = set_precision(unary_union([l for l in lines if l.length > 1e-6]), 1e-3)
    faces = list(polygonize(merged))
    keep = []
    for f in faces:
        rp = f.representative_point()
        if axis == 0:
            p3 = (value, -rp.x, rp.y)
        else:
            p3 = (rp.x, value, rp.y)
        if mesh.contains([p3])[0]:
            keep.append(f)
    return unary_union(keep) if keep else None


def section_drawing(lay, path):
    W, H = 420.0, 297.0
    svg = SVG(W, H)
    z = lay['z']; g = lay['g']
    S = 2.0  # drawing scale 2:1
    parts = [("tray-L", "#9aa3ad", "tray tub (printed)"), ("ring-L", "#d9e8f3", "light ring (translucent print)"), ("frame-L", "#6c757f", "frame (printed)"),
             ("plate-L", "#c8d3dc", "plate"), ("oled-cover-L", "#3a3f47", "acrylic cover")]
    ph = [("pcb", "#2f6f4f", "PCB"), ("socket", "#444", "hot-swap socket"), ("switch-housing", "#b9b9c2", "switch"),
          ("keycap", "#202226", "keycap"), ("battery", "#e0b050", "battery 6 mm"), ("led-underglow", "#b36ae2", "underglow LED"), ("controller", "#284a8c", "controller"),
          ("usb-c", "#cfcfd4", "USB-C"), ("oled-pcb", "#3c6fd0", "OLED"), ("oled-glass", "#111", "OLED glass"),
          ("header", "#555", "sockets"), ("gasket", ORANGE, "gasket"), ("foot", "#333", "foot")]
    meshes = [(trimesh.load(os.path.join(OUT, f + ".stl")), col, lab) for f, col, lab in parts]
    for f, col, lab in ph:
        m = trimesh.load(os.path.join(OUT, "assembly", f + "-L.stl"))
        meshes.append((m, col, lab))

    def draw_section(axis, value, x0, y0, title, u_range):
        svg.text(x0, y0 - 6, title, 4.2, weight="bold")
        tx = lambda u, v: (x0 + (u - u_range[0]) * S, y0 + (z['tower_top'] + 10 - v) * S)
        for m, col, lab in meshes:
            pieces = m.split(only_watertight=True) if len(m.faces) < 20000 else [m]
            for piece in pieces:
                if not piece.is_watertight:
                    continue
                sp = section_polys(piece, axis, value)
                if sp is None or sp.is_empty:
                    continue
                sp = sp.intersection(box(u_range[0], -10, u_range[1], 60))
                if sp.is_empty:
                    continue
                svg.path_poly(sp, tx, stroke=INK, sw=0.2, fill=col)
        # z ladder
        zl = [("floor", z['floor']), ("floor top", z['floor_top']), ("battery pocket floor", z['batt_pocket_floor']),
              ("socket bottom", z['socket_bottom']), ("PCB bottom", z['pcb_bottom']), ("PCB top", z['pcb_top']),
              ("tub / light ring split", P.RING_Z0), ("ring top / frame split", z['split']), ("plate bottom", z['plate_bottom']), ("plate top", z['plate_top']),
              ("case top", z['case_top']), ("tower top", z['tower_top'])]
        if axis == 0 and abs(value - lay['usb_x']) < 1:
            zl = [("floor", z['floor']), ("PCB top", z['pcb_top']), ("USB-C centre (EST)", z['usb_center']),
                  ("controller bottom (EST)", z['ctrl_bottom']), ("controller top (EST)", z['ctrl_top']),
                  ("OLED underside (EST)", z['oled_bottom']), ("OLED top (EST)", z['oled_top']), ("roof underside", z['tower_roof_under']),
                  ("acrylic bottom", z['cover_bottom']), ("tower top", z['tower_top'])]
        xr = x0 + (u_range[1] - u_range[0]) * S + 6
        last = -99
        for i, (lab, v) in enumerate(sorted(zl, key=lambda t: t[1])):
            X, Y = tx(u_range[1], v)
            ytxt = min(Y, last - 3.6) if last > -99 else Y
            svg.line(X, Y, xr, Y, stroke=BLUE, sw=0.12, dash="0.8,0.6")
            svg.line(xr, Y, xr + 4, ytxt, stroke=BLUE, sw=0.12)
            svg.text(xr + 5, ytxt + 1.0, f"z = {v:5.2f}  {lab}", 2.7, fill=BLUE)
            last = ytxt
        # u scale ticks
        X0, Y0 = tx(u_range[0], -4)
        svg.line(X0, Y0, X0 + 20 * S, Y0, stroke=INK, sw=0.4)
        svg.text(X0 + 10 * S, Y0 + 4, "20 mm", 2.6, "middle")

    usb_x = lay['usb_x']
    draw_section(0, usb_x, 20, 50, f"Section A-A: through the controller column (x = {usb_x:.1f}), 2:1 - rear (USB slot) at the left", (-8, 100))
    bx = lay['batt_c'][0]
    draw_section(0, bx, 20, 165, f"Section B-B: through the battery pocket under column 4 (x = {bx:.1f}), 2:1", (-8, 90))
    # legend
    lx, ly = 300, 176
    svg.text(lx, ly - 14, f"Variant: {P.VARIANT}  (Rev {P.REV})", 3.4, fill=RED, weight="bold")
    svg.text(lx, ly - 6, "Legend", 3.4, weight="bold")
    for i, (f, col, lab) in enumerate(parts + ph):
        svg.rect(lx, ly + i * 4.2 - 2.6, 5, 3, fill=col, sw=0.15)
        svg.text(lx + 7, ly + i * 4.2, lab, 2.7)
    svg.text(lx, ly + (len(parts) + len(ph)) * 4.2 + 3, "EST = depends on the sockets/OLED you buy: measure,", 2.5, fill=GREY)
    svg.text(lx, ly + (len(parts) + len(ph)) * 4.2 + 6.5, "edit src/params.py and rebuild if different.", 2.5, fill=GREY)
    title_block(svg, W - 150, H - 30, 135, "Sections / z-stack", "gasket-mounted plate, PCB hangs from the switches", "2:1 (A3)", "sheet 2/3")
    svg.save(path, "sections")


def bottom_drawing(lay, path):
    W, H = 297.0, 210.0
    svg = SVG(W, H)
    co = lay['case_outer']; b = co.bounds
    # viewed from below: mirror x
    cx = (b[0] + b[2]) / 2
    ox = W / 2; oy = 30 - b[1]
    tx = lambda x, y: (ox - (x - cx), y + oy)
    svg.text(15, 15, "Bottom view - LEFT tray (as you see it when the case is upside down)", 5, weight="bold")
    svg.path_poly(co, tx, sw=0.5, fill="#f6f7f9")
    for i, (x, y) in enumerate(lay['screws']):
        X, Y = tx(x, y)
        svg.circle(X, Y, P.SCREW_HEAD_D / 2, stroke=BLUE, sw=0.3, fill="white")
        svg.circle(X, Y, P.SCREW_CLEAR_D / 2, stroke=BLUE, sw=0.2)
        svg.text(X + 3, Y - 2.5, f"S{i + 1}", 2.6, fill=BLUE, weight="bold")
    for (x, y) in lay['feet']:
        X, Y = tx(x, y)
        svg.circle(X, Y, P.FOOT_D / 2, stroke=INK, sw=0.3, fill="#e3e6ea")
    X, Y = tx(30, 35)
    svg.text(X, Y + 3.5, "L", 10, "middle", GREY, weight="bold")
    notes = [f"Counterbore d {P.SCREW_HEAD_D} x {P.SCREW_HEAD_DEPTH} deep, through-hole d {P.SCREW_CLEAR_D} (blue)",
             f"Rubber feet recess d {P.FOOT_D} x {P.FOOT_DEPTH} deep (grey) - for 10 mm self-adhesive bumpons",
             "Optional tent-foot.stl (x2 per half) plugs into the two recesses nearest the thumb/controller side: ~4 degree tent",
             "Engraved L/R letter reads correctly from below"]
    for i, n in enumerate(notes):
        svg.text(15, H - 40 + i * 4.5, n, 2.8)
    title_block(svg, W - 140, H - 26, 125, "Bottom view - left", "screw access and feet", "1:1 (A4)", "sheet 3/3")
    svg.save(path, "bottom view")


def main():
    os.makedirs(DR, exist_ok=True)
    lay = make_layout()
    fit_template(lay, "L", os.path.join(OUT, "fit-L.svg"))
    fit_template(lay, "R", os.path.join(OUT, "fit-R.svg"))
    top_drawing(lay, os.path.join(DR, "top-L.svg"))
    section_drawing(lay, os.path.join(DR, "sections.svg"))
    bottom_drawing(lay, os.path.join(DR, "bottom-L.svg"))
    print("drawings written")


if __name__ == '__main__':
    main()
