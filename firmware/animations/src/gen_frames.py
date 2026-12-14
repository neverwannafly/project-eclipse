#!/usr/bin/env python3
"""Generate the Project Eclipse OLED animation frames (1-bit, 32x128 portrait).

    firmware/.venv/bin/python firmware/animations/src/gen_frames.py

Outputs (all reproducible, fixed RNG seeds):
    animations/frames/rocket_00.png .. rocket_23.png   (left half, ZMK central)
    animations/frames/planet_00.png .. planet_23.png   (right half, ZMK peripheral)
    animations/frames/font5x7.png                      (HUD font sheet for png2c.py)
    animations/preview/*.gif, *_sheet.png              (for the guide)

Pixel convention: 1 = lit OLED pixel, 0 = dark.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hud  # noqa: E402

ROOT = os.path.dirname(HERE)
FRAMES = os.path.join(ROOT, "frames")
PREVIEW = os.path.join(ROOT, "preview")

W, H = hud.W, hud.H
N = 24              # frames per loop (8 fps -> 3 s loop)
FPS = 8

BAYER4 = (np.array([[0, 8, 2, 10],
                    [12, 4, 14, 6],
                    [3, 11, 1, 9],
                    [15, 7, 13, 5]]) + 0.5) / 16.0


def blank():
    return np.zeros((H, W), dtype=np.uint8)


def put(img, x, y, v=1):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        img[y, x] = v


def dilate(mask):
    out = mask.copy()
    out[1:, :] |= mask[:-1, :]
    out[:-1, :] |= mask[1:, :]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


def frame_chrome(img):
    """Clear the HUD bands and draw the two dotted dividers (static art)."""
    img[hud.TOP_BAND[0]:hud.TOP_BAND[1] + 1, :] = 0
    img[hud.BOT_BAND[0]:hud.BOT_BAND[1] + 1, :] = 0
    img[hud.DIV_TOP, :] = 0
    img[hud.DIV_BOT, :] = 0
    img[hud.DIV_TOP, 0::2] = 1
    img[hud.DIV_BOT, 0::2] = 1
    return img


def clip_art(img):
    img[:hud.ART[0], :] = 0
    img[hud.ART[1] + 1:, :] = 0
    return img


# --------------------------------------------------------------------------
# LEFT: rocket
# --------------------------------------------------------------------------
STAR_PERIOD = 96  # star field repeats every 96 rows; speeds below divide it


def make_starfield(seed):
    rnd = random.Random(seed)
    streaks = [(rnd.randrange(0, W), rnd.randrange(0, STAR_PERIOD), rnd.choice([4, 5, 6]))
               for _ in range(7)]
    dots = [(rnd.randrange(0, W), rnd.randrange(0, STAR_PERIOD)) for _ in range(12)]
    far = [(rnd.randrange(0, W), rnd.randrange(hud.ART[0], hud.ART[1]), rnd.randrange(N))
           for _ in range(10)]
    return streaks, dots, far


ROCKET_STARS = make_starfield(7)
FLAME_RND = random.Random(11)
FLAME = [(FLAME_RND.choice([14, 16, 18, 20, 23]), FLAME_RND.choice([3.8, 4.2, 4.6]),
          FLAME_RND.randrange(3)) for _ in range(N)]
SPARKS = [(FLAME_RND.randrange(N), FLAME_RND.uniform(-3.5, 3.5)) for _ in range(14)]


def rocket_mask(dy):
    """Return (body, shade) masks for the rocket; dy = vertical bob offset."""
    body = blank()
    detail = blank()  # pixels to force dark inside the body (panel lines, window)
    cx = 15.5
    nose_top, nose_bot = 19 + dy, 36 + dy
    body_bot = 66 + dy
    for y in range(H):
        yy = y
        hw = None
        if nose_top <= yy < nose_bot:
            t = (yy - nose_top + 0.5) / (nose_bot - nose_top)
            hw = 5.0 * math.sqrt(t) ** 1.15
        elif nose_bot <= yy <= body_bot:
            hw = 5.0
        if hw is not None:
            for x in range(W):
                if abs(x + 0.5 - cx) <= hw + 0.01:
                    body[y, x] = 1
    # fins: swept back, from y=50 to y=72
    for y in range(50 + dy, 73 + dy):
        t = (y - (50 + dy)) / 18.0
        ext = min(1.0, t) * 6.0
        if y > 68 + dy:
            ext = 6.0 - (y - (68 + dy)) * 0.6
        for x in range(W):
            d = abs(x + 0.5 - cx)
            if 5.0 < d <= 5.0 + ext + 0.01:
                body[y, x] = 1
    # centre fin seen edge-on (thin vertical blade below body)
    for y in range(60 + dy, 73 + dy):
        body[y, 15] = body[y, 16] = 1
    # nozzle / engine bell
    for y in range(67 + dy, 71 + dy):
        hw = 2.5 + (y - (67 + dy)) * 0.45
        for x in range(W):
            if abs(x + 0.5 - cx) <= hw:
                body[y, x] = 1

    # --- details (dark pixels carved into the lit body) ---
    # nose/body seam and a lower panel line
    for x in range(11, 21):
        detail[nose_bot, x] = 1
        detail[56 + dy, x] = 1
    # window: dark glass, lit ring, dark frame outline, one glint pixel
    wy = 44 + dy
    for y in range(wy - 5, wy + 6):
        for x in range(W):
            r = math.hypot(x + 0.5 - cx, y + 0.5 - wy)
            if r < 2.0 or 3.0 <= r < 3.8:
                detail[y, x] = 1
    detail[wy - 2, 15] = 0  # glint
    # separation line between fins and body
    for y in range(57 + dy, 69 + dy):
        detail[y, 10] = 1
        detail[y, 21] = 1
    # nozzle rim line
    for x in range(12, 20):
        detail[67 + dy, x] = 1
    # right-side shading: dithered dark stripe on the body (light from upper-left)
    for y in range(nose_top + 4, body_bot + 1):
        for x in (19, 20):
            if body[y, x] and (x + y) % 2 == 0:
                detail[y, x] = 1
    # rivets on left fin
    return body, detail


def flame_mask(f, dy):
    """Outer flame outline + dark gap + hot inner core; flickers per frame."""
    length, width, wob = FLAME[f]
    rnd = random.Random(1000 + f)
    outer = blank()
    gap = blank()
    core = blank()
    top = 71 + dy
    cx = 15.5
    for y in range(top, top + length + 1):
        t = (y - top) / length
        jitter = rnd.uniform(-0.3, 0.3)
        hw = width * (1.0 - t) ** 0.75 + jitter * (0.3 + t)
        if t < 0.15:
            hw = max(hw, 3.2)
        for x in range(W):
            d = abs(x + 0.5 - cx + (0.6 if wob == 1 and t > 0.5 else 0)
                    - (0.6 if wob == 2 and t > 0.5 else 0))
            if d <= hw:
                outer[y, x] = 1
                if d <= hw - 1.15 and t > 0.05:
                    gap[y, x] = 1
                if t < 0.68 and d <= 1.4 * (1.0 - t / 0.68) + 0.35 and t > 0.08:
                    core[y, x] = 1
    return outer, gap, core


def rocket_frame(f):
    img = blank()
    streaks, dots, far = ROCKET_STARS
    # far stars: static, twinkle (off for 2 frames of the 24)
    for (x, y, ph) in far:
        if (f - ph) % N not in (0, 1):
            put(img, x, y)
        elif (f - ph) % N == 0:
            put(img, x - 1, y); put(img, x + 1, y); put(img, x, y - 1); put(img, x, y + 1)
    # mid stars: 4 px/frame
    for (x, y0) in dots:
        y = (y0 + 4 * f) % STAR_PERIOD
        for k in (0, STAR_PERIOD):
            put(img, x, y + k)
    # streaks: 8 px/frame
    for (x, y0, ln) in streaks:
        y = (y0 + 8 * f) % STAR_PERIOD
        for k in (0, STAR_PERIOD):
            for j in range(ln):
                put(img, x, y + k - j)

    dy = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0] [f % 12]
    body, detail = rocket_mask(dy)
    fl, fgap, fcore = flame_mask(f, dy)
    # sparks falling out of the flame
    sparks = blank()
    for (s, xo) in SPARKS:
        age = (f - s) % N
        if age < 5:
            y = 71 + dy + FLAME[s][0] - 2 + age * 6
            put(sparks, 15.5 + xo * (1 + age * 0.4), y)
    ship = body | fl
    # dark halo so stars never touch the ship
    halo = dilate(ship)
    img[halo == 1] = 0
    img |= sparks
    img[halo == 1] = 0
    img |= body
    img[(detail == 1) & (body == 1)] = 0
    img |= fl
    img[fgap == 1] = 0
    img |= fcore
    return frame_chrome(clip_art(img))


# --------------------------------------------------------------------------
# RIGHT: ringed planet + orbiting moon (with a tiny eclipse shadow)
# --------------------------------------------------------------------------
PCX, PCY, PR = 15.5, 63.5, 9.2
LIGHT = np.array([-0.38, -0.30, 0.875])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
RING_A, RING_B = 15.3, 4.6       # ring ellipse radii (screen px)
RING_IN = 0.78                   # inner edge as a fraction of the outer ellipse
RING_TILT = math.radians(-12)    # ring rotated in-screen
ORBIT_A = 40.0
ORBIT_TILT = math.radians(9.5)   # how far the orbit plane is turned toward us
ORBIT_SLANT = math.radians(-7)   # in-screen rotation of the orbit ellipse
MOON_R = 3.1

PLANET_RND = random.Random(23)
PSTARS = [(PLANET_RND.randrange(W), PLANET_RND.randrange(hud.ART[0], hud.ART[1]),
           PLANET_RND.randrange(N)) for _ in range(16)]


def moon_pos(t):
    y0, z0 = ORBIT_A * math.cos(t), ORBIT_A * math.sin(t)
    x = z0 * math.sin(ORBIT_TILT)
    z = z0 * math.cos(ORBIT_TILT)
    xs = x * math.cos(ORBIT_SLANT) - y0 * math.sin(ORBIT_SLANT)
    ys = x * math.sin(ORBIT_SLANT) + y0 * math.cos(ORBIT_SLANT)
    return PCX + xs, PCY + ys, z


def sphere_pixels(cx, cy, r):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            dx, dy = (x + 0.5 - cx) / r, (y + 0.5 - cy) / r
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                yield x, y, dx, dy, math.sqrt(1 - d2)


def tone(v, x, y):
    """3-level tone map: solid / 50 % checker / 12 % sparse / off."""
    if v > 0.42:
        return 1
    if v > 0.22:
        return 1 if (x + y) % 2 == 0 else 0
    if v > 0.10:
        return 1 if (x % 2 == 0 and y % 4 == (x // 2 % 2) * 2) else 0
    return 0


def ring_masks():
    """Two thin concentric ellipse lines. Returns (front, back) masks; front = lower half."""
    front, back = blank(), blank()
    c, s = math.cos(RING_TILT), math.sin(RING_TILT)
    for k, scale in enumerate((1.0,)):
        a, b = RING_A * scale, RING_B * scale
        for i in range(720):
            th = 2 * math.pi * i / 720
            u, v = a * math.cos(th), b * math.sin(th)
            x = PCX + u * c - v * s
            y = PCY + u * s + v * c
            xi, yi = int(math.floor(x)), int(math.floor(y))
            if 0 <= xi < W and 0 <= yi < H:
                (front if math.sin(th) > 0 else back)[yi, xi] = 1
    return front, back


RING_FRONT, RING_BACK = ring_masks()


def planet_frame(f):
    img = blank()
    for (x, y, ph) in PSTARS:
        a = (f - ph) % N
        if a == 0:
            for (ox, oy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                put(img, x + ox, y + oy)
        elif a not in (1, 12):
            put(img, x, y)
    # shooting star in frames 14..17 (top-right to lower-left)
    if 14 <= f <= 17:
        k = f - 14
        hx, hy = 28 - k * 6, 18 + k * 4
        for j in range(6):
            put(img, hx + j, hy - j * 0.7)

    t = 2 * math.pi * f / N
    mx, my, mz = moon_pos(t)
    front = mz > 0

    disc = blank()
    planet = blank()
    rot = 2 * math.pi * f / N  # the storm spot goes round once per loop
    for x, y, nx, ny, nz in sphere_pixels(PCX, PCY, PR):
        if not (0 <= x < W and 0 <= y < H):
            continue
        disc[y, x] = 1
        shade = max(0.0, float(np.dot([nx, ny, nz], LIGHT)))
        lon = math.atan2(nx, nz) + rot
        v = 0.08 + 1.1 * shade
        # cloud belts as darker lines
        if abs(ny + 0.36) < 0.06:
            v *= 0.0   # thin dark cloud belt
        elif abs(ny + 0.10) < 0.06:
            v *= 0.5   # lighter belt (dithered)
        sx = math.atan2(math.sin(lon), math.cos(lon))
        if abs(sx) < 0.40 and abs(ny - 0.16) < 0.11 and nz > 0.2:
            v *= 0.25  # storm spot
        planet[y, x] = tone(v, x, y)

    # ring shadow on the planet body (just below the front ring)
    ring_shadow = np.roll(RING_FRONT, 1, axis=0) & disc & ~RING_FRONT

    moon = blank()
    moon_disc = blank()
    for x, y, nx, ny, nz in sphere_pixels(mx, my, MOON_R):
        if 0 <= x < W and 0 <= y < H:
            moon_disc[y, x] = 1
            shade = max(0.0, float(np.dot([nx, ny, nz], LIGHT)))
            moon[y, x] = 1 if shade > 0.18 else tone(0.35, x, y)
    # craters
    put(moon, mx - 0.5, my + 0.6, 0)

    def layer(mask_px, mask_shape):
        img[dilate(mask_shape) == 1] = 0
        img[:] |= mask_px

    # back to front: [moon if behind] -> ring back -> planet -> ring front -> [moon if in front]
    if not front:
        layer(moon, moon_disc)
    img[RING_BACK == 1] = 0
    img |= RING_BACK
    p = planet.copy()
    layer(p, disc)
    rf = RING_FRONT.copy()
    img[dilate(rf) & ~rf & disc == 1] = 0   # dark gap between ring and planet
    img |= rf
    if front:
        # eclipse: the moon's shadow falls on the planet, offset away from the light
        for x, y, *_ in sphere_pixels(mx + 2.5, my + 2.0, MOON_R * 0.9):
            if 0 <= x < W and 0 <= y < H and disc[y, x]:
                img[y, x] = 0
        layer(moon, moon_disc)
    return frame_chrome(clip_art(img))


# --------------------------------------------------------------------------
# output
# --------------------------------------------------------------------------
def save_png(arr, path):
    Image.fromarray((arr * 255).astype(np.uint8), "L").convert("1").save(path)


def font_sheet():
    """One row of glyphs, 6 px pitch, in hud.FONT_ORDER. Used by png2c.py."""
    chars = hud.FONT_ORDER
    sheet = np.zeros((hud.GLYPH_H, len(chars) * hud.ADVANCE), dtype=np.uint8)
    for i, ch in enumerate(chars):
        for gy, row in enumerate(hud.FONT[ch]):
            for gx, c in enumerate(row):
                if c == "#":
                    sheet[gy, i * hud.ADVANCE + gx] = 1
    return sheet, chars


OLED_ON = (170, 225, 255)
OLED_OFF = (8, 10, 14)


def with_hud(arr, level, text):
    a = arr.copy()

    def setpx(x, y):
        if 0 <= x < W and 0 <= y < H:
            a[y, x] = 1

    def clear_band(y0, y1):
        a[y0:y1 + 1, :] = 0

    hud.draw_hud(setpx, clear_band, level, text)
    return a


def to_rgb(arr, scale=4, gap=True):
    h, w = arr.shape
    rgb = np.zeros((h * scale, w * scale, 3), dtype=np.uint8)
    rgb[:, :] = OLED_OFF
    for y in range(h):
        for x in range(w):
            if arr[y, x]:
                y0, x0 = y * scale, x * scale
                s = scale - (1 if gap and scale >= 3 else 0)
                rgb[y0:y0 + s, x0:x0 + s] = OLED_ON
    return rgb


def gif(frames, path, scale=4):
    ims = [Image.fromarray(to_rgb(fr, scale)).convert("P", palette=Image.ADAPTIVE, colors=4)
           for fr in frames]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=int(1000 / FPS),
                loop=0, disposal=1)


def keyboard_pair_gif(left, right, path, scale=4):
    """Both halves side by side, as they sit on the keyboard (with HUD mock-up)."""
    pad = 10
    out = []
    for f in range(N):
        l = to_rgb(with_hud(left[f], 87, "BASE"), scale)
        r = to_rgb(with_hud(right[f], 92, "LINK"), scale)
        h = l.shape[0] + 2 * pad
        w = l.shape[1] * 2 + 3 * pad + 40
        canvas = np.zeros((h, w, 3), dtype=np.uint8)
        canvas[:] = (28, 28, 32)
        canvas[pad:pad + l.shape[0], pad:pad + l.shape[1]] = l
        x2 = w - pad - r.shape[1]
        canvas[pad:pad + r.shape[0], x2:x2 + r.shape[1]] = r
        out.append(Image.fromarray(canvas).convert("P", palette=Image.ADAPTIVE, colors=8))
    out[0].save(path, save_all=True, append_images=out[1:], duration=int(1000 / FPS), loop=0)


def contact_sheet(frames, path, scale=3, cols=12):
    pad = 4
    fh, fw = H * scale, W * scale
    rows = math.ceil(len(frames) / cols)
    sheet = np.zeros((rows * (fh + pad) + pad, cols * (fw + pad) + pad, 3), dtype=np.uint8)
    sheet[:] = (40, 40, 46)
    for i, fr in enumerate(frames):
        r, c = divmod(i, cols)
        y0, x0 = pad + r * (fh + pad), pad + c * (fw + pad)
        sheet[y0:y0 + fh, x0:x0 + fw] = to_rgb(fr, scale)
    Image.fromarray(sheet).save(path)


def main():
    os.makedirs(FRAMES, exist_ok=True)
    os.makedirs(PREVIEW, exist_ok=True)
    rockets = [rocket_frame(f) for f in range(N)]
    planets = [planet_frame(f) for f in range(N)]
    for f in range(N):
        save_png(rockets[f], os.path.join(FRAMES, f"rocket_{f:02d}.png"))
        save_png(planets[f], os.path.join(FRAMES, f"planet_{f:02d}.png"))
    sheet, chars = font_sheet()
    save_png(sheet, os.path.join(FRAMES, "font5x7.png"))
    with open(os.path.join(FRAMES, "font5x7.txt"), "w") as fh:
        fh.write(chars + "\n")

    gif(rockets, os.path.join(PREVIEW, "rocket.gif"))
    gif(planets, os.path.join(PREVIEW, "planet.gif"))
    gif([with_hud(r, 87, "BASE") for r in rockets], os.path.join(PREVIEW, "rocket_hud.gif"))
    gif([with_hud(p, 92, "LINK") for p in planets], os.path.join(PREVIEW, "planet_hud.gif"))
    keyboard_pair_gif(rockets, planets, os.path.join(PREVIEW, "both_halves.gif"))
    contact_sheet(rockets, os.path.join(PREVIEW, "rocket_sheet.png"))
    contact_sheet(planets, os.path.join(PREVIEW, "planet_sheet.png"))
    # one large still of each with HUD, for the guide
    Image.fromarray(to_rgb(with_hud(rockets[0], 87, "LOWER"), 8)).save(
        os.path.join(PREVIEW, "rocket_still_8x.png"))
    Image.fromarray(to_rgb(with_hud(planets[3], 64, "LINK"), 8)).save(
        os.path.join(PREVIEW, "planet_still_8x.png"))
    print(f"wrote {N} rocket + {N} planet frames to {FRAMES}")


if __name__ == "__main__":
    main()
