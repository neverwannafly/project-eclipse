"""Prepare demo assets from the CAD + firmware outputs (read-only inputs).

Run from anywhere:  render/.venv/bin/python -I render/tools/prep_assets.py

Writes render/demo/assets/:
  assembly.glb, assembly.json        copied from cad/out/ (Rev C, standard headers)
  sandwich.glb, sandwich.json        copied from cad/out/sandwich/ (option A, clear acrylic sandwich)
  keys.json                          key id -> {label, rot, w} + 4 keymap layers
  oled/rocket_<LAYER>.png            24-frame sprite sheets (768x128, 1-bit, white = lit)
  oled/planet_LINK.png               with the real HUD (hud.py from firmware/animations)
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "firmware" / "animations" / "src"))
import hud  # noqa: E402  (pure python, read-only use)
from PIL import Image  # noqa: E402

OUT = ROOT / "render" / "demo" / "assets"
(OUT / "oled").mkdir(parents=True, exist_ok=True)
CAD = ROOT / "cad" / "out"
FRAMES = ROOT / "firmware" / "animations" / "frames"

shutil.copy(CAD / "assembly.glb", OUT / "assembly.glb")
shutil.copy(CAD / "assembly.json", OUT / "assembly.json")
shutil.copy(CAD / "sandwich" / "assembly.glb", OUT / "sandwich.glb")
shutil.copy(CAD / "sandwich" / "assembly.json", OUT / "sandwich.json")

# ---------------------------------------------------------------- OLED sheets
N = 24


def load(name, i):
    im = Image.open(FRAMES / f"{name}_{i:02d}.png").convert("L")
    assert im.size == (hud.W, hud.H), im.size
    return [[1 if im.getpixel((x, y)) > 127 else 0 for x in range(hud.W)] for y in range(hud.H)]


def with_hud(px, level, text):
    a = [row[:] for row in px]

    def setpx(x, y):
        if 0 <= x < hud.W and 0 <= y < hud.H:
            a[y][x] = 1

    def clear_band(y0, y1):
        for y in range(y0, y1 + 1):
            a[y] = [0] * hud.W

    hud.draw_hud(setpx, clear_band, level, text)
    return a


def sheet(name, level, text):
    im = Image.new("L", (hud.W * N, hud.H), 0)
    for i in range(N):
        f = with_hud(load(name, i), level, text)
        for y in range(hud.H):
            for x in range(hud.W):
                if f[y][x]:
                    im.putpixel((i * hud.W + x, y), 255)
    p = OUT / "oled" / f"{name}_{text}.png"
    im.convert("1").save(p, optimize=True)
    return p


for layer in ("BASE", "LOWER", "RAISE", "ADJ"):
    sheet("rocket", 87, layer)
sheet("planet", 92, "LINK")

# ---------------------------------------------------------------- keys + keymap
geo = json.loads((CAD / "geometry.json").read_text())
keys = {}
for k in geo["keys_left"] + geo["keys_right"]:
    keys[k["id"]] = {"label": k["label"], "rot": k["rot"], "w": k["w"], "row": k["row"], "col": k["col"]}

KC = {
    "TAB": "TAB", "BSPC": "BSPC", "LCTRL": "CTRL", "LSHFT": "SHIFT", "ESC": "ESC", "LGUI": "⌘", "LALT": "⌥",
    "SPACE": "SPACE", "RET": "ENTER", "SEMI": ";", "SQT": "'", "COMMA": ",", "DOT": ".", "FSLH": "/",
    "GRAVE": "`", "EXCL": "!", "AT": "@", "HASH": "#", "DLLR": "$", "PRCNT": "%", "CARET": "^", "AMPS": "&",
    "ASTRK": "*", "LPAR": "(", "RPAR": ")", "PIPE": "|", "TILDE": "~", "UNDER": "_", "PLUS": "+", "MINUS": "-",
    "EQUAL": "=", "LBRC": "{", "RBRC": "}", "LBKT": "[", "RBKT": "]", "BSLH": "\\", "DEL": "DEL",
    "C_PREV": "⏮", "C_VOL_DN": "VOL-", "C_VOL_UP": "VOL+", "C_NEXT": "⏭", "C_PP": "⏯",
    "LEFT": "←", "DOWN": "↓", "UP": "↑", "RIGHT": "→", "C_BRI_DN": "BRI-", "C_BRI_UP": "BRI+",
    "HOME": "HOME", "PG_DN": "PGDN", "PG_UP": "PGUP", "END": "END", "C_MUTE": "MUTE",
    "LG(LS(N4))": "SCRN", "LC(LG(Q))": "LOCK",
}


def legend(b):
    parts = b.split()
    beh, args = parts[0], parts[1:]
    if beh == "&kp":
        a = args[0]
        if re.fullmatch(r"N\d", a):
            return a[1]
        if re.fullmatch(r"F\d+", a) or re.fullmatch(r"[A-Z]", a):
            return a
        return KC.get(a, a)
    if beh == "&mo":
        return args[0]
    if beh == "&bt":
        if args[0] == "BT_SEL":
            return "BT" + args[1]
        return {"BT_CLR": "BTCLR", "BT_CLR_ALL": "CLR ALL"}.get(args[0], args[0])
    if beh == "&out":
        return {"OUT_USB": "USB", "OUT_BLE": "BLE", "OUT_TOG": "OUT"}.get(args[0], args[0])
    return {"&none": "", "&trans": None, "&bootloader": "BOOT", "&sys_reset": "RESET",
            "&studio_unlock": "STUDIO"}.get(beh, beh)


km = (ROOT / "firmware" / "zmk-config" / "config" / "corne.keymap").read_text()
km = re.sub(r"//[^\n]*", "", km)
km = re.sub(r"/\*.*?\*/", "", km, flags=re.S)
layers = []
for m in re.finditer(r"display-name\s*=\s*\"(\w+)\";\s*bindings\s*=\s*<(.*?)>;", km, re.S):
    name, body = m.group(1), m.group(2)
    binds = ["&" + t.strip() for t in body.split("&") if t.strip()]
    assert len(binds) == 42, (name, len(binds))
    ids = []
    for r in range(3):
        ids += [f"L_R{r}C{c}" for c in range(6)] + [f"R_R{r}C{c}" for c in range(6, 12)]
    ids += ["L_R3C3", "L_R3C4", "L_R3C5", "R_R3C6", "R_R3C7", "R_R3C8"]
    layers.append({"name": name, "legends": {i: legend(b) for i, b in zip(ids, binds)}})

sgeo = json.loads((CAD / "sandwich" / "geometry-sandwich.json").read_text())
sasm = json.loads((CAD / "sandwich" / "assembly.json").read_text())
json.dump({"keys": keys, "layers": layers, "case_outline_left": geo["case_outline_left"],
           "mirror_x": geo["demo_layout"]["mirror_x"],
           "sandwich_outline_left": sgeo["bottom_plate_outline_left"], "sandwich_mirror_x": sasm["demo_mirror_x"]}, open(OUT / "keys.json", "w"), indent=1, ensure_ascii=False)
print("ok:", [l["name"] for l in layers], len(keys), "keys")
