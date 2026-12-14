"""Offscreen preview renders (pyrender) of every part and of the assembly -> out/previews/*.png"""
import os, sys, math, json
import numpy as np
import trimesh, pyrender
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import params as P
ROOT = os.path.dirname(HERE)
OUT = os.environ.get("ECLIPSE_OUT", os.path.join(ROOT, "out", P.VARIANT))
PV = os.path.join(OUT, "previews")


def look_at(eye, target, up=(0, 0, 1)):
    eye, target, up = map(np.asarray, (eye, target, up))
    f = target - eye; f = f / np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4)
    m[:3, 0] = s; m[:3, 1] = u; m[:3, 2] = -f; m[:3, 3] = eye
    return m


def _view(lo, hi, view):
    c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2
    dirs = {"iso": (-0.5, -1.25, 0.95), "iso2": (0.5, 1.1, 1.2), "top": (0, -0.0001, 1),
            "bottom": (0, -0.0001, -1), "rear": (0.25, 1.3, 0.55), "front": (0.1, -1.4, 0.45)}
    d = np.array(dirs[view], float); d /= np.linalg.norm(d)
    return c, r, d


def render(meshes, path, view="iso", size=(1400, 950), bg=(0.94, 0.94, 0.95), edges=True, fov=30.0):
    """Small numpy z-buffer rasterizer (pyrender's GL path is unreliable on macOS)."""
    W, H = size
    SS = 2  # supersampling
    w, h = W * SS, H * SS
    allv = np.vstack([m.vertices for m, _ in meshes])
    lo, hi = allv.min(0), allv.max(0)
    c, r, d = _view(lo, hi, view)
    eye = c + d * r * 3.2
    up = np.array((0, 1, 0)) if view in ("top", "bottom") else np.array((0, 0, 1.0))
    f = c - eye; f /= np.linalg.norm(f)
    sx = np.cross(f, up); sx /= np.linalg.norm(sx)
    uy = np.cross(sx, f)
    focal = 0.5 * h / math.tan(math.radians(fov) / 2)
    img = np.ones((h, w, 3)) * np.array(bg)
    zb = np.full((h, w), np.inf)
    light_dirs = [(np.array(v, float) / np.linalg.norm(v), k) for v, k in
                  (((-0.35, -0.55, 0.85), 0.75), ((0.7, 0.4, 0.4), 0.30), ((-0.2, 0.9, 0.2), 0.18))]
    # fit: compute projected extents to scale
    def proj(P):
        q = P - eye
        x = q @ sx; y = q @ uy; z = q @ f
        return np.stack([w / 2 + focal * x / z, h / 2 - focal * y / z, z], 1)
    pa = proj(allv)
    span = max((pa[:, 0].max() - pa[:, 0].min()) / (0.9 * w), (pa[:, 1].max() - pa[:, 1].min()) / (0.9 * h))
    cxp = (pa[:, 0].max() + pa[:, 0].min()) / 2; cyp = (pa[:, 1].max() + pa[:, 1].min()) / 2
    def proj2(P):
        q = proj(P)
        q[:, 0] = (q[:, 0] - cxp) / span + w / 2
        q[:, 1] = (q[:, 1] - cyp) / span + h / 2
        return q
    edge_jobs = []
    for m, color in meshes:
        V = proj2(m.vertices)
        F = m.faces
        N = m.face_normals
        base = np.array(color[:3])
        shade = np.full(len(F), 0.22)
        for L, k in light_dirs:
            shade += k * np.clip(N @ L, 0, None)
        # back faces of thin open shells: use abs for robustness
        cols = np.clip(base[None, :] * shade[:, None] * 1.15 + 0.04, 0, 1)
        alpha = color[3]
        tri = V[F]
        for i in range(len(F)):
            t = tri[i]
            x0 = int(max(0, math.floor(t[:, 0].min()))); x1 = int(min(w - 1, math.ceil(t[:, 0].max())))
            y0 = int(max(0, math.floor(t[:, 1].min()))); y1 = int(min(h - 1, math.ceil(t[:, 1].max())))
            if x1 < x0 or y1 < y0:
                continue
            (ax, ay, az), (bx, by, bz), (cx_, cy_, cz) = t
            den = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
            if abs(den) < 1e-9:
                continue
            xs = np.arange(x0, x1 + 1) + 0.5; ys = np.arange(y0, y1 + 1) + 0.5
            X, Y = np.meshgrid(xs, ys)
            l1 = ((by - cy_) * (X - cx_) + (cx_ - bx) * (Y - cy_)) / den
            l2 = ((cy_ - ay) * (X - cx_) + (ax - cx_) * (Y - cy_)) / den
            l3 = 1 - l1 - l2
            inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
            if not inside.any():
                continue
            Z = l1 * az + l2 * bz + l3 * cz
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            ok = inside & (Z < sub)
            if alpha >= 1:
                sub[ok] = Z[ok]
                img[y0:y1 + 1, x0:x1 + 1][ok] = cols[i]
            else:
                im = img[y0:y1 + 1, x0:x1 + 1]
                im[ok] = im[ok] * (1 - alpha) + cols[i] * alpha
        if edges:
            fe = m.face_adjacency_edges[m.face_adjacency_angles > np.radians(35)]
            if len(fe):
                edge_jobs.append((V, fe, np.clip(base * 0.35, 0, 1)))
    # edges with depth test (small bias)
    for V, fe, ec in edge_jobs:
        for a, b in fe:
            pa_, pb_ = V[a], V[b]
            n = int(max(abs(pb_[0] - pa_[0]), abs(pb_[1] - pa_[1]))) + 1
            tt = np.linspace(0, 1, n)
            P = pa_[None, :] * (1 - tt[:, None]) + pb_[None, :] * tt[:, None]
            xi = P[:, 0].astype(int); yi = P[:, 1].astype(int)
            ok = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h)
            xi, yi, zz = xi[ok], yi[ok], P[ok, 2]
            vis = zz <= zb[yi, xi] + r * 0.004
            img[yi[vis], xi[vis]] = ec
    out = (img * 255).astype(np.uint8)
    Image.fromarray(out).resize((W, H), Image.LANCZOS).save(path)


def main():
    os.makedirs(PV, exist_ok=True)
    blk = (0.42, 0.43, 0.46, 1.0)
    parts = {"tray-L": blk, "ring-L": (0.72, 0.80, 0.88, 1.0), "frame-L": blk, "plate-L": (0.6, 0.65, 0.7, 1.0), "oled-cover-L": (0.1, 0.1, 0.12, 1.0),
             "coupon": (0.3, 0.45, 0.7, 1.0), "tent-foot": blk, "tray-R": blk, "frame-R": blk}
    for name, col in parts.items():
        m = trimesh.load(os.path.join(OUT, name + ".stl"))
        render([(m, col)], os.path.join(PV, f"{name}.png"), "iso")
    render([(trimesh.load(os.path.join(OUT, "tray-L.stl")), blk)], os.path.join(PV, "tray-L-bottom.png"), "bottom")
    render([(trimesh.load(os.path.join(OUT, "tray-L.stl")), blk)], os.path.join(PV, "tray-L-top.png"), "top")
    render([(trimesh.load(os.path.join(OUT, "frame-L.stl")), blk)], os.path.join(PV, "frame-L-bottom.png"), "bottom")
    render([(trimesh.load(os.path.join(OUT, "tray-L.stl")), blk), (trimesh.load(os.path.join(OUT, "ring-L.stl")), (0.72, 0.80, 0.88, 1.0)),
            (trimesh.load(os.path.join(OUT, "frame-L.stl")), (0.22, 0.22, 0.25, 1))],
           os.path.join(PV, "case-L-rear.png"), "rear")
    # assembly from the manifest
    man = json.load(open(os.path.join(OUT, "assembly.json")))
    seen = set(); meshes = []
    for p in man["parts"]:
        key = (p["file"], tuple(p["position"]))
        if key in seen:
            continue
        seen.add(key)
        m = trimesh.load(os.path.join(OUT, p["file"]))
        m.apply_translation(p["position"])
        hexc = p["color"].lstrip("#")
        col = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [p["opacity"]]
        if p["kind"] in ("led-underglow", "led-perkey"):
            col = [0.70, 0.35, 0.95, 1]
        if p["kind"] in ("keycap",):
            col = [0.07, 0.07, 0.075, 1]
        meshes.append((m, col))
    render(meshes, os.path.join(PV, "assembly.png"), "iso")
    render(meshes, os.path.join(PV, "assembly-top.png"), "top")
    nokeys = [(m, c) for (m, c), p in zip(meshes, [q for q in man["parts"]]) ] if False else None
    # case + plate + electronics without keycaps (shows OLED tower, plate, battery hidden)
    sel = []
    seen = set()
    for p in man["parts"]:
        key = (p["file"], tuple(p["position"]))
        if key in seen or p["kind"] in ("keycap", "switch-stem", "switch-housing") or p["half"] != "L":
            continue
        seen.add(key)
        m = trimesh.load(os.path.join(OUT, p["file"])); m.apply_translation(p["position"])
        hexc = p["color"].lstrip("#")
        col = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [p["opacity"]]
        sel.append((m, col))
    render(sel, os.path.join(PV, "assembly-L-nokeys.png"), "iso")
    print("previews in", PV)


if __name__ == '__main__':
    main()
