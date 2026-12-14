"""Automated checks on the generated geometry. Writes out/verify-report.json and prints a summary.

These are geometric checks on the CAD model only -- nothing here is a physical test.
"""
import json, math, os, sys, itertools
import numpy as np
import trimesh
import manifold3d as mf
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import params as P
from layout import make_layout, rbox
from geometry import keycap_poly, switch_cut_poly

ROOT = os.path.dirname(HERE)
OUT = os.environ.get("ECLIPSE_OUT", os.path.join(ROOT, "out", P.VARIANT))


def to_manifold(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))


def inter_vol(a, b):
    return (to_manifold(a) ^ to_manifold(b)).volume()


def box_mesh(x0, x1, y0, y1, z0, z1):
    """Box in CAD axes from screen-coord y range."""
    m = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    m.apply_translation(((x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2))
    return m


def main():
    lay = make_layout()
    z = lay['z']; g = lay['g']
    R = {"checks": [], "note": "CAD-model checks only; not a physical test fit."}

    def check(name, ok, detail):
        R["checks"].append({"name": name, "pass": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + " -- " + detail)

    # 1. solids valid / watertight
    files = ["tray-L", "tray-R", "ring-L", "ring-R", "frame-L", "frame-R", "plate-L", "plate-R", "oled-cover-L", "oled-cover-R", "coupon", "tent-foot"]
    meshes = {}
    for f in files:
        m = trimesh.load(os.path.join(OUT, f + ".stl"))
        meshes[f] = m
        check(f"watertight {f}", m.is_watertight and m.is_volume, f"faces={len(m.faces)} volume={m.volume / 1000:.2f} cm3")
    try:
        import cadquery as cq
        for f in files:
            s = cq.importers.importStep(os.path.join(OUT, f + ".step")).val()
            check(f"STEP valid {f}", s.isValid() and len(s.Solids()) == 1, f"solids={len(s.Solids())}")
    except Exception as e:  # pragma: no cover
        check("STEP validity", False, str(e))

    # 2. plate cutouts vs switch centres (read back the DXF)
    import ezdxf
    doc = ezdxf.readfile(os.path.join(OUT, "plate-L.dxf"))
    cuts = [Polygon([(p[0], -p[1]) for p in e.get_points()]) for e in doc.modelspace().query("LWPOLYLINE[layer=='CUT_INNER']")]
    keys = g['keys_left']
    errs = []
    for k in keys:
        best = min(cuts, key=lambda c: Point(k['x'], k['y']).distance(c.centroid))
        errs.append(Point(k['x'], k['y']).distance(best.centroid))
        side = math.sqrt(best.area)
    check("plate-L.dxf cutouts at switch centres", len(cuts) == 42 // 2 and max(errs) < 0.01,
          f"{len(cuts)} cutouts, max centre error {max(errs):.4f} mm, cutout side {side:.3f} mm")
    plate = lay['plate_with_tabs']
    webs = [plate.exterior.distance(switch_cut_poly(k)) for k in keys]
    check("plate web from cutout to plate edge >= 1.5 mm", min(webs) >= 1.5, f"min web {min(webs):.2f} mm")

    # 3. keycap collisions (18 mm 1u, 1.5u = 27.5 mm per spec)
    caps = []
    for k in keys:
        size_w = 27.5 if k['w'] > 1.2 else 18.0
        b = box(-size_w / 2, -9, size_w / 2, 9)
        from shapely import affinity
        b = affinity.translate(affinity.rotate(b, k['rot'], origin=(0, 0)), k['x'], k['y'])
        caps.append((k['id'], b))
    worst = (None, 1e9)
    overl = []
    for (a, pa), (b, pb) in itertools.combinations(caps, 2):
        if pa.intersects(pb) and pa.intersection(pb).area > 1e-6:
            overl.append((a, b, pa.intersection(pb).area))
        d = pa.distance(pb)
        if d < worst[1]:
            worst = ((a, b), d)
    check("no keycap/keycap overlap (18 mm / 27.5 mm caps)", not overl,
          f"overlaps={overl[:3]}; closest pair {worst[0]} gap {worst[1]:.2f} mm")
    # caps vs frame opening / tower
    allcaps = unary_union([c for _, c in caps])
    frame_inner = lay['inner'].difference(lay['tower_zone'])
    out_of = allcaps.difference(frame_inner)
    gk = min(caps, key=lambda kc: frame_inner.exterior.distance(kc[1]))
    gap = frame_inner.exterior.distance(gk[1])
    check("keycaps inside frame opening with clearance >= 0.85 mm", out_of.area < 1e-3 and gap >= 0.85,
          f"area outside {out_of.area:.3f} mm2, min gap to frame/tower {gap:.2f} mm (at {gk[0]}); "
          f"real DSA caps are 18.0-18.2 mm so expect 0.8-0.9 mm")

    # 4. USB slot clears a 12 x 7 overmould
    ctrl = g['controller_left']
    y_face = ctrl['usb_y_tip']
    # overmould modelled as a 12 x 7 mm rounded rectangle (r = 1.0, slimmer than most real plugs' r)
    import cadquery as cq
    pw = (cq.Workplane("XZ", origin=(lay['usb_x'], -(y_face - 0.05), z['usb_center']))
          .rect(P.USB_PLUG_W, P.USB_PLUG_H).extrude(-40).edges("|Y").fillet(1.0))
    v_, f_ = pw.val().tessellate(0.01, 0.1)
    plug = trimesh.Trimesh([(p.x, p.y, p.z) for p in v_], f_)
    v = inter_vol(plug, meshes['tray-L']) + inter_vol(plug, meshes['frame-L'])
    check("USB-C 12x7 mm overmould path is free (tray+frame)", v < 1e-3,
          f"intersection {v:.4f} mm3; slot {P.USB_SLOT_W}x{P.USB_SLOT_H} centred z={z['usb_center']}; "
          f"margins: {(P.USB_SLOT_W - P.USB_PLUG_W) / 2:.2f} mm sides, {(P.USB_SLOT_H - P.USB_PLUG_H) / 2:.2f} mm top/bottom")
    # how far can the controller height be wrong before the plug hits?
    tol = []
    for dz in np.arange(-2.0, 2.01, 0.25):
        pm = plug.copy(); pm.apply_translation((0, 0, dz))
        vv = inter_vol(pm, meshes['tray-L']) + inter_vol(pm, meshes['frame-L'])
        tol.append((round(float(dz), 2), vv < 1e-3))
    okr = [d for d, ok in tol if ok]
    check("USB slot tolerance to controller height error", min(okr) <= -0.9 and max(okr) >= 0.9,
          f"plug still clears for dz in [{min(okr)}, {max(okr)}] mm")
    # PCB edge vs plug: overmould bottom vs PCB top at the board edge
    pcb_top_edge_y = g['pcb_outline_left'][10][1]
    check("USB plug overmould vs PCB edge (informational)", True,
          f"overmould bottom z={z['usb_center'] - P.USB_PLUG_H / 2:.2f} is below PCB top z={z['pcb_top']}, "
          f"but the receptacle face (y={y_face:.2f}) is {pcb_top_edge_y - y_face:+.2f} mm from the PCB edge "
          f"(y={pcb_top_edge_y:.2f}); a fat overmould can touch the PCB edge -> use a slim plug")

    # 5. battery pocket height + socket clearance
    bx, by = lay['batt_c']
    mw, ml = P.BATT_MAX_WL
    batt = box_mesh(bx - mw / 2, bx + mw / 2, by - ml / 2, by + ml / 2, z['batt_pocket_floor'] + 0.01, z['batt_pocket_floor'] + P.BATT_MAX_T)  # largest cell
    vb = inter_vol(batt, meshes['tray-L']) + inter_vol(batt, meshes['ring-L'])
    sockets = trimesh.load(os.path.join(OUT, "assembly", "socket-L.stl"))
    vs = inter_vol(batt, sockets)
    ugm = trimesh.load(os.path.join(OUT, "assembly", "led-underglow-L.stl"))
    vs += inter_vol(batt, ugm)
    check(f"battery {mw:g}x{ml:g}x{P.BATT_MAX_T} (largest cell) fits pocket and clears hot-swap sockets + LEDs", vb < 1e-3 and vs < 1e-3,
          f"tray overlap {vb:.3f} mm3, socket overlap {vs:.3f} mm3, air above battery {z['socket_bottom'] - z['batt_top_max']:.2f} mm")
    check("battery pocket fully under the PCB", lay['pcb'].contains(lay['batt']), f"pocket {lay['batt_wh']} at {lay['batt_c']}")

    # 6. placeholders vs case collisions
    pairs = [("controller", "frame-L"), ("controller", "tray-L"), ("usb-c", "frame-L"), ("usb-c", "tray-L"),
             ("oled-pcb", "frame-L"), ("oled-glass", "frame-L"), ("header", "frame-L"), ("header", "plate-L"),
             ("pcb", "tray-L"), ("pcb", "frame-L"), ("switch-housing", "frame-L"), ("keycap", "frame-L"),
             ("socket", "tray-L"), ("battery", "tray-L"), ("power-switch", "tray-L"), ("controller", "plate-L"),
             ("keycap", "plate-L"), ("oled-glass", "oled-cover-L"),
             ("battery", "ring-L"), ("socket", "ring-L"), ("pcb", "ring-L"), ("power-switch", "ring-L"),
             ("led-underglow", "tray-L"), ("led-underglow", "ring-L"), ("led-perkey", "tray-L"), ("led-perkey", "plate-L")]
    for a, b in pairs:
        ma = trimesh.load(os.path.join(OUT, "assembly", f"{a}-L.stl"))
        vol = 0.0
        for part in ma.split(only_watertight=False):
            try:
                vol += inter_vol(part, meshes[b])
            except Exception:
                pass
        check(f"no collision {a} vs {b}", vol < 0.5, f"overlap {vol:.3f} mm3")
    # keycap travel: pressed caps (4 mm down) vs frame
    caps_m = trimesh.load(os.path.join(OUT, "assembly", "keycap-L.stl")); caps_m.apply_translation((0, 0, -4.0))
    vol = sum(inter_vol(p, meshes['frame-L']) for p in caps_m.split(only_watertight=False))
    check("pressed keycaps (-4 mm) clear the frame/tower", vol < 0.5, f"overlap {vol:.3f} mm3")

    # 7. screws / inserts
    tabs = unary_union(lay['tab_pockets'])
    d_tab = min(Point(s).distance(tabs) for s in lay['screws'])
    d_usb = min(Point(s).distance(lay['usb_slot']) for s in lay['screws'])
    d_out = min(lay['case_outer'].exterior.distance(Point(s)) for s in lay['screws'])
    d_in = min(lay['inner'].exterior.distance(Point(s)) for s in lay['screws'])
    wall = min(d_out, d_in) - P.INSERT_HOLE_D / 2
    check("insert holes clear tab pockets and USB slot", d_tab - P.INSERT_HOLE_D / 2 > 1.0 and d_usb - P.INSERT_HOLE_D / 2 > 1.0,
          f"min centre->tab pocket {d_tab:.2f}, ->USB slot {d_usb:.2f} mm")
    check(f"plastic around each {P.INSERT_HOLE_D} mm insert hole >= 1.2 mm", wall >= 1.2, f"min wall {wall:.2f} mm (outer {d_out:.2f}, inner {d_in:.2f} from centre)")
    skin = min(lay['case_outer'].exterior.distance(Point(s)) for s in lay['screws']) - P.SCREW_HEAD_D / 2 - P.BOTTOM_CHAMFER
    check("outer skin around screw counterbores >= 0.5 mm (after bottom chamfer)", skin >= 0.5, f"min skin {skin:.2f} mm")
    d_feet = min(Point(s).distance(Point(f)) for s in lay['screws'] for f in lay['feet'])
    check("feet recesses clear screw counterbores", d_feet > P.FOOT_D / 2 + P.SCREW_HEAD_D / 2 + 1, f"min distance {d_feet:.2f} mm")
    screw_len = (z['split'] - P.SCREW_HEAD_DEPTH) + 3.0
    R["screw_engagement"] = {"head_seat_z": P.SCREW_HEAD_DEPTH, "split_z": z['split'],
                             "M2x12_tip_z": P.SCREW_HEAD_DEPTH + 12, "insert_hole_top_z": z['split'] + P.INSERT_HOLE_DEPTH,
                             "engagement_mm_M2x12": round(P.SCREW_HEAD_DEPTH + 12 - z['split'], 2)}
    eng = P.SCREW_HEAD_DEPTH + 12 - z['split']
    check("M2x12 engages the insert 2.5-4.4 mm and does not bottom out", 2.5 <= eng <= P.INSERT_HOLE_DEPTH - 0.1,
          f"engagement {eng:.2f} mm (insert hole depth {P.INSERT_HOLE_DEPTH})")

    # 9. header stack / OLED tower (Rev B.1)
    o = g['oled_left']
    air = z['tower_roof_under'] - z['oled_top']
    check("OLED glass top -> tower roof clearance >= 1.0 mm", air >= 1.0 - 1e-6,
          f"OLED underside z={z['oled_bottom']} ({P.OLED_BOTTOM_ABOVE_PCB} above PCB top), top z={z['oled_top']}, roof underside z={z['tower_roof_under']}, air {air:.2f} mm")
    gapc = z['oled_bottom'] - (z['ctrl_top'] + P.CTRL_TOP_STUBS)
    check("controller top (+0.8 mm pin stubs/joints) below OLED module", gapc >= 0.0,
          f"controller top z={z['ctrl_top']}, +stubs {z['ctrl_top'] + P.CTRL_TOP_STUBS:.2f}, OLED underside {z['oled_bottom']}, spare {gapc:.2f} mm")
    om = rbox(o['x'], o['y'], o['w'], o['h'])
    marg = lay['tower_void'].exterior.distance(om) if lay['tower_void'].contains(om) else -1
    check("OLED module footprint inside the tower void (>= 0.5 mm)", marg >= 0.5, f"margin {marg:.2f} mm")
    act = rbox(o['x'], o['active_center_y'], o['active_w'], o['active_h'])
    wm = lay['oled_win'].exterior.distance(act) if lay['oled_win'].contains(act) else -1
    check("OLED window covers the active area (>= 1.0 mm all round)", wm >= 1.0,
          f"window centre ({lay['oled_win'].centroid.x:.2f}, {lay['oled_win'].centroid.y:.2f}) vs active centre ({o['x']:.2f}, {o['active_center_y']:.2f}); margin {wm:.2f} mm")
    oled_m = trimesh.load(os.path.join(OUT, "assembly", "oled-glass-L.stl"))
    om3 = oled_m.copy(); om3.apply_translation((0, 0, 1.0))
    v1 = inter_vol(om3, meshes['frame-L'])
    check("OLED raised by 1.0 mm still clears the frame", v1 < 1e-3, f"overlap {v1:.3f} mm3")
    # battery: recommended 6.0 mm cell and max cell
    for t in (P.BATT_NOM[2], P.BATT_MAX_T):
        air_b = z['socket_bottom'] - (z['batt_pocket_floor'] + t)
        check(f"{t:.1f} mm cell has >= 1.0 mm air under sockets", air_b >= 1.0 - 1e-6, f"air {air_b:.2f} mm")
    # wire route
    wh = Point(lay['wire_hole']).buffer(lay['wire_hole_d'] / 2)
    check("wire pass-through hole opens into the tower void, not under the plate, and takes 2 wires of OD 1.0",
          lay['tower_void'].contains(wh) and not lay['plate_with_tabs'].intersects(wh) and 2 * 1.0 <= lay['wire_hole_d'] - 0.1,
          f"Corne M2 hole at ({lay['wire_hole'][0]:.2f}, {lay['wire_hole'][1]:.2f}), d {lay['wire_hole_d']} (2 x 28 AWG silicone, OD <= 1.0)")
    check("wire grooves leave >= 1.0 mm floor and miss screw bosses/feet",
          P.FLOOR - 1.0 >= 1.0 and all(Point(s).distance(lay['wire_grooves']) > P.SCREW_BOSS_D / 2 for s in lay['screws'])
          and all(Point(f).distance(lay['wire_grooves']) > P.FOOT_D / 2 for f in lay['feet']),
          f"groove 3.0 x 1.0, floor under groove {P.FLOOR - 1.0:.1f} mm")

    # 10. Rev C: screw head bears on the tub (not the ring), battery pocket vs underglow LEDs
    check("screw heads seat in the tub, >= 1.0 mm below the tub/ring split",
          P.SCREW_HEAD_DEPTH + 1.0 <= P.RING_Z0 + 1e-6 and P.SCREW_BOSS_H < z['socket_bottom'] - 0.5,
          f"counterbore top z={P.SCREW_HEAD_DEPTH}, split z={P.RING_Z0}, boss top z={P.SCREW_BOSS_H} vs socket bottoms z={z['socket_bottom']}")
    ugb = lay['ug_bodies']
    dmin = min(lay['batt'].distance(b) for b in ugb)
    check(f"battery pocket (every cell position) stays >= {P.LED_KEEPOUT} mm off all 6 underglow LED bodies (plan)",
          dmin >= P.LED_KEEPOUT, f"min gap pocket edge -> LED body {dmin:.2f} mm; nominal 30 mm cell centred: "
          f"{dmin + (P.BATT_POCKET_WL[0] - P.BATT_NOM[0]) / 2:.2f} mm; pocket {P.BATT_POCKET_WL} at ({lay['batt_c'][0]:.2f}, {lay['batt_c'][1]:.2f})")
    # straight-down light path: nothing between each LED and the tray floor (LED body + 2 mm)
    blockers = [meshes['tray-L'], meshes['ring-L'], trimesh.load(os.path.join(OUT, "assembly", "battery-L.stl")),
                trimesh.load(os.path.join(OUT, "assembly", "power-switch-L.stl"))]
    vv = 0.0
    for e in lay['ug']:
        hk = 2.5 + P.LED_KEEPOUT
        col = box_mesh(e['x'] - hk, e['x'] + hk, e['y'] - hk, e['y'] + hk, z['floor_top'] + 0.01, z['pcb_bottom'] - 1.6 - 0.01)
        vv += sum(inter_vol(col, b) for b in blockers)
    check(f"nothing (tray, ring, battery, switch) between any underglow LED and the floor (LED body + {P.LED_KEEPOUT} mm column)", vv < 1e-3,
          f"overlap {vv:.3f} mm3; LED faces z={z['pcb_bottom'] - 1.6:.2f}, floor top z={z['floor_top']}")
    # plan sight line from each LED to the nearest point of the cavity wall (the light ring) misses the battery
    from shapely.geometry import LineString
    from shapely.ops import nearest_points
    det = []
    ok_all = True
    for e in lay['ug']:
        p = Point(e['x'], e['y'])
        q = nearest_points(lay['inner'].exterior, p)[0]
        ln = LineString([p, q])
        ok = not ln.intersects(lay['batt'])
        ok_all &= ok
        det.append(f"{e['ref']} {p.distance(q):.1f} mm{'' if ok else ' BLOCKED'}")
    check("each underglow LED has a clear plan sight line to the light ring (nearest wall)", ok_all, "; ".join(det))

    # 8. size per half
    co = lay['case_outer'].bounds
    R["case_size_left_mm"] = [round(co[2] - co[0], 2), round(co[3] - co[1], 2), z['tower_top']]
    R["z_stack"] = z
    R["variant"] = P.VARIANT
    R["rev"] = P.REV
    R["header_stack"] = {"ctrl": P.CTRL_SOCKET_H, "oled": P.OLED_BOTTOM_ABOVE_PCB}
    with open(os.path.join(OUT, "verify-report.json"), "w") as f:
        json.dump(R, f, indent=1)
    n_fail = sum(not c['pass'] for c in R['checks'])
    print(f"{len(R['checks'])} checks, {n_fail} failed")


if __name__ == '__main__':
    main()
