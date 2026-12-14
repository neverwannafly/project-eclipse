"""Demo assembly: printed parts + simple placeholder solids -> GLB + STLs + assembly.json.

CAD axes: X right, Y away from the user (Y = -y of geometry.json), Z up, mm.
GLB axes (glTF, Y-up): gx = X, gy = Z, gz = -Y (= y of geometry.json, toward the viewer). Units mm.
"""
import json, math, os, sys
import numpy as np
import trimesh
from shapely.geometry import Polygon, box, Point
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import params as P
from layout import make_layout, rbox
from geometry import keycap_poly, switch_cut_poly

ROOT = os.path.dirname(HERE)
OUT = os.environ.get("ECLIPSE_OUT", os.path.join(ROOT, "out", P.VARIANT))
ADIR = os.path.join(OUT, "assembly")
DEMO_GAP = 40.0   # mm between the two case outlines in the demo

COLORS = {  # name: (rgba 0-1, metallic, roughness, material hint)
    "tray": ((0.08, 0.08, 0.09, 1), 0.0, 0.55, "PETG matte black (printed)"),
    "frame": ((0.11, 0.11, 0.12, 1), 0.0, 0.45, "PETG matte black (printed)"),
    "plate": ((0.75, 0.78, 0.80, 0.55), 0.0, 0.2, "polycarbonate 1.5 mm (laser cut) or printed PETG"),
    "oled-cover": ((0.05, 0.05, 0.07, 0.55), 0.0, 0.05, "smoked acrylic 1.5 mm"),
    "pcb": ((0.06, 0.06, 0.07, 1), 0.2, 0.5, "FR4 PCB, black solder mask"),
    "socket": ((0.15, 0.15, 0.15, 1), 0.0, 0.6, "Kailh hot-swap socket"),
    "switch-housing": ((0.20, 0.20, 0.22, 1), 0.0, 0.4, "LEOBOG Reaper housing (approx)"),
    "switch-stem": ((0.85, 0.15, 0.15, 1), 0.0, 0.4, "switch stem"),
    "keycap": ((0.04, 0.04, 0.045, 1), 0.0, 0.8, "black PBT DSA blank"),
    "controller": ((0.05, 0.08, 0.20, 1), 0.2, 0.5, "nRF52840 Pro Micro board"),
    "usb-c": ((0.75, 0.75, 0.78, 1), 1.0, 0.3, "USB-C receptacle"),
    "header": ((0.02, 0.02, 0.02, 1), 0.0, 0.6, "machine-pin sockets"),
    "oled-pcb": ((0.05, 0.15, 0.45, 1), 0.1, 0.5, "OLED module PCB"),
    "oled-glass": ((0.01, 0.01, 0.01, 1), 0.0, 0.05, "OLED glass"),
    "oled-screen": ((0.35, 0.85, 1.0, 1), 0.0, 0.3, "OLED active area (emissive in demo)"),
    "battery": ((0.80, 0.80, 0.82, 1), 0.6, 0.35, "LiPo pouch 603050 placeholder (6 x 30 x 50 mm)"),
    "ring": ((0.85, 0.88, 0.92, 0.45), 0.0, 0.25, "light ring: translucent / clear PETG (printed), glows from the underglow"),
    "led-underglow": ((0.97, 0.97, 0.94, 1), 0.0, 0.3, "WS2812B 5050 underglow LED, emits DOWN (-Z CAD, -Y glTF), lit colour set by the demo"),
    "led-perkey": ((0.97, 0.97, 0.94, 1), 0.0, 0.3, "SK6812MINI-E per-key LED, reverse-mounted, emits UP (+Z CAD, +Y glTF) into the switch"),
    "power-switch": ((0.25, 0.25, 0.28, 1), 0.5, 0.4, "slide switch"),
    "gasket": ((0.95, 0.55, 0.15, 1), 0.0, 0.9, "PORON / silicone strip"),
    "foot": ((0.15, 0.15, 0.15, 1), 0.0, 0.9, "rubber foot"),
}


def ex(poly, z0, z1):
    """shapely polygon (screen coords) -> trimesh prism in CAD axes."""
    p = affinity.scale(poly, 1, -1, origin=(0, 0))
    m = trimesh.creation.extrude_polygon(p, z1 - z0)
    m.apply_translation((0, 0, z0))
    return m


def frustum(poly_bot, poly_top, z0, z1):
    a = np.array([(x, -y, z0) for x, y in poly_bot.exterior.coords])
    b = np.array([(x, -y, z1) for x, y in poly_top.exterior.coords])
    return trimesh.convex.convex_hull(np.vstack([a, b]))


def cylinder(x, y, d, z0, z1):
    m = trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=32)
    m.apply_translation((x, -y, (z0 + z1) / 2))
    return m


def placeholders(lay):
    z = lay['z']
    g = lay['g']
    parts = {}

    def add(kind, name, mesh):
        parts.setdefault(kind, []).append((name, mesh))

    # PCB
    add("pcb", "pcb", ex(lay['pcb'], z['pcb_bottom'], z['pcb_top']))
    for k in g['keys_left']:
        kid = k['id']
        th = k['rot']
        # hot-swap socket body under the PCB (local x -5.9..4.4, y -6.6..-1.1 incl. pads ~ -8.4..7.1)
        sb = box(-7.0, -6.8, 6.0, -1.2)
        sb = affinity.rotate(sb, th, origin=(0, 0)); sb = affinity.translate(sb, k['x'], k['y'])
        add("socket", f"socket-{kid}", ex(sb, z['socket_bottom'], z['pcb_bottom']))
        # switch: bottom housing in plate opening, top housing tapered, stem
        sq = lambda s: affinity.translate(affinity.rotate(box(-s / 2, -s / 2, s / 2, s / 2), th, origin=(0, 0)), k['x'], k['y'])
        hb = ex(sq(13.9), z['pcb_top'], z['plate_top'])
        ht = frustum(sq(15.6), sq(11.0), z['plate_top'], z['plate_top'] + 6.6)
        add("switch-housing", f"switch-{kid}", trimesh.util.concatenate([hb, ht]))
        st = ex(sq(5.5), z['plate_top'] + 6.6, z['plate_top'] + 10.2)
        add("switch-stem", f"stem-{kid}", st)
        # DSA-ish keycap
        cb = keycap_poly(k, 18.0)
        w_top = 12.7
        u = 19.05
        wt = (k['w'] - 1) * u + w_top
        ct = affinity.translate(affinity.rotate(box(-wt / 2, -w_top / 2, wt / 2, w_top / 2), th, origin=(0, 0)), k['x'], k['y'])
        cap_z0 = z['plate_top'] + 6.0
        cap = frustum(cb.buffer(-0.6, join_style=1).buffer(0.6, join_style=1), ct.buffer(-1.0, join_style=1).buffer(1.0, join_style=1), cap_z0, cap_z0 + 7.6)
        add("keycap", f"keycap-{kid}", cap)
    # controller
    c = g['controller_left']
    cb = rbox(c['x'], c['y'], c['w'], c['h'])
    add("controller", "controller", ex(cb, z['ctrl_bottom'], z['ctrl_top']))
    usb = rbox(c['usb_x'], c['usb_y_tip'] + 7.35 / 2, 8.94, 7.35, 1.0)
    add("usb-c", "usb-c", ex(usb, z['usb_bottom'], z['ctrl_bottom']))
    for sx in (-7.61, 7.61):
        add("header", f"socket-strip{'L' if sx < 0 else 'R'}", ex(rbox(c['x'] + sx, c['y'] + 0.3, 2.5, 30.5), z['pcb_top'], z['ctrl_bottom']))
    # OLED
    o = g['oled_left']
    hx = o['x']
    add("header", "oled-header", ex(rbox(hx, o['header_pins'][0][1], 10.2, 2.5), z['pcb_top'], z['oled_bottom']))
    add("oled-pcb", "oled-pcb", ex(rbox(o['x'], o['y'], o['w'], o['h']), z['oled_bottom'], z['oled_bottom'] + 1.2))
    add("oled-glass", "oled-glass", ex(rbox(o['x'], o['y'] - 2.5, 11.5, 30.0), z['oled_bottom'] + 1.2, z['oled_top']))
    add("oled-screen", "oled-screen", ex(rbox(o['x'], o['active_center_y'], o['active_w'], o['active_h']), z['oled_top'], z['oled_top'] + 0.05))
    # battery 603050 (6 x 30 x 50) in the pocket (Rev C)
    bx, by = lay['batt_c']
    bw, bl, bt = P.BATT_NOM
    add("battery", "battery", ex(rbox(bx, by, bw, bl, 1.0), z['batt_pocket_floor'], z['batt_pocket_floor'] + bt))
    # RGB LEDs from the KiCad file (Rev C demo nodes)
    for i, e in enumerate(g['leds_underglow_left']):
        add("led-underglow", f"led-ug-L{i + 1}", ex(rbox(e['x'], e['y'], 5.0, 5.0, 0.3), z['pcb_bottom'] - 1.6, z['pcb_bottom']))
    for e in g['leds_perkey_left']:
        add("led-perkey", f"led-key-{e['key']}", ex(rbox(e['x'], e['y'], 3.2, 2.8, 0.2, e['rot']), z['pcb_bottom'] - 0.6, z['pcb_top'] - 0.1))
    # power switch
    px, py = lay['psw_x'], lay['psw_wall_y']
    add("power-switch", "power-switch", trimesh.util.concatenate([
        ex(rbox(px, py - 2.3, 12.0, 4.0), P.FLOOR + 0.2, P.FLOOR + 5.0),
        ex(rbox(px + 1.0, py - P.PSW_BODY[1] - 1.6, 1.6, 3.2), P.FLOOR + 1.8, P.FLOOR + 3.4)]))
    # gaskets above and below every tab (compressed thickness)
    for i, t in enumerate(lay['tabs']):
        gp = t['poly'].intersection(lay['case_outer'])
        add("gasket", f"gasket-low-{i}", ex(gp, z['split'], z['plate_bottom']))
        add("gasket", f"gasket-high-{i}", ex(gp, z['plate_top'], z['tab_pocket_top']))
    # rubber feet
    for i, (x, y) in enumerate(lay['feet']):
        add("foot", f"foot-{i}", cylinder(x, y, 10.0, P.FOOT_DEPTH - 3.0, P.FOOT_DEPTH))
    return parts


def right_name(name):
    """keycap-L_R0C0 -> keycap-R_R0C11 (mirror: right col = 11 - left col)."""
    import re
    m = re.match(r"(.*)-L_R(\d)C(\d+)$", name)
    mu = re.match(r"led-ug-L(\d+)$", name)
    if mu:
        return f"led-ug-R{mu.group(1)}"
    if not m:
        return name + "-R"
    return f"{m.group(1)}-R_R{m.group(2)}C{11 - int(m.group(3))}"


def mirror_mesh(m, mx):
    m = m.copy()
    m.apply_transform(trimesh.transformations.reflection_matrix((mx, 0, 0), (1, 0, 0)))
    m.fix_normals() if not m.is_watertight else None
    return m


def material(kind):
    rgba, met, rough, _ = COLORS[kind]
    return trimesh.visual.material.PBRMaterial(
        name=kind, baseColorFactor=[int(255 * v) for v in rgba], metallicFactor=met, roughnessFactor=rough,
        alphaMode="BLEND" if rgba[3] < 1 else "OPAQUE", doubleSided=rgba[3] < 1)


def main():
    lay = make_layout()
    mx = lay['g']['mirror_x']
    outer_max_x = lay['case_outer'].bounds[2]
    demo_mx = outer_max_x + DEMO_GAP / 2
    shift_R = 2 * (demo_mx - mx)    # right-half print files are mirrored about mx; move them
    os.makedirs(ADIR, exist_ok=True)

    to_gltf = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)
    scene = trimesh.Scene()
    manifest = {"units": "mm",
                "axes_cad": "X right, Y away from user, Z up (STL files are in these axes)",
                "axes_glb": "glTF Y-up: gx = X, gy = Z, gz = -Y (toward the viewer). Already applied inside assembly.glb",
                "demo_mirror_x": round(demo_mx, 3),
                "note": "position = translation to apply to the STL (CAD axes) to place it in the demo. "
                        "Right-half print STLs are mirrored about x=%.3f (KiCad panel spacing) and need the "
                        "shift; placeholder STLs in out/assembly/ are already placed." % mx,
                "z_stack": lay['z'], "parts": []}

    def push(name, mesh, kind, file, pos, group, half):
        m = mesh.copy()
        m.apply_translation(pos)
        m.visual = trimesh.visual.TextureVisuals(material=material(kind))
        m2 = m.copy(); m2.apply_transform(to_gltf)
        scene.add_geometry(m2, node_name=name, geom_name=name)
        rgba = COLORS[kind][0]
        manifest["parts"].append({"name": name, "file": file, "kind": kind, "half": half, "group": group,
                                  "color": "#%02x%02x%02x" % tuple(int(255 * v) for v in rgba[:3]),
                                  "opacity": rgba[3], "material": COLORS[kind][3],
                                  "position": [round(v, 3) for v in pos]})

    # printed / cut parts
    for half in ("L", "R"):
        pos = (0, 0, 0) if half == "L" else (shift_R, 0, 0)
        for nm, kind in (("tray", "tray"), ("ring", "ring"), ("frame", "frame"), ("plate", "plate"), ("oled-cover", "oled-cover")):
            fn = f"{nm}-{half}.stl"
            m = trimesh.load(os.path.join(OUT, fn))
            push(f"{nm}-{half}", m, kind, fn, pos, "case", half)

    ph = placeholders(lay)
    combined = []
    for kind, items in ph.items():
        for half in ("L", "R"):
            meshes = []
            for name, m in items:
                mm = m if half == "L" else mirror_mesh(m, demo_mx)
                meshes.append((name, mm))
            merged = trimesh.util.concatenate([m for _, m in meshes])
            fn = f"assembly/{kind}-{half}.stl"
            merged.export(os.path.join(OUT, fn))
            if kind in ("keycap", "switch-stem", "led-underglow", "led-perkey"):   # individually addressable in the GLB
                for name, m in meshes:
                    push(right_name(name) if half == "R" else name, m, kind, fn, (0, 0, 0), "placeholder", half)
                    # the STL is shared by all items of this kind: give each node its own placed box (CAD axes, mm)
                    manifest["parts"][-1]["bbox_cad"] = [[round(float(v), 3) for v in r] for r in m.bounds]
            else:
                push(f"{kind}-{half}", merged, kind, fn, (0, 0, 0), "placeholder", half)
    scene.export(os.path.join(OUT, "assembly.glb"))
    # combined STL (single colourless mesh, everything placed)
    geo = [g.copy() for g in scene.dump()]
    comb = trimesh.util.concatenate(geo)
    comb.apply_transform(np.linalg.inv(to_gltf))
    comb.export(os.path.join(OUT, "assembly-combined.stl"))
    # de-duplicate manifest entries for per-key nodes (keep them, but they share a file)
    with open(os.path.join(OUT, "assembly.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print("parts:", len(manifest["parts"]), "demo_mx", demo_mx, "shift_R", shift_R)


if __name__ == '__main__':
    main()
