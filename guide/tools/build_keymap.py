#!/usr/bin/env python3
"""Render the 4-layer keymap diagram for guide/index.html straight from
firmware/zmk-config/config/corne.keymap (legends) and cad/out/geometry.json
(key positions), so the guide can never drift from the real keymap.

Usage:  python3 guide/tools/build_keymap.py
It rewrites the block between <!--KEYMAP:BEGIN--> and <!--KEYMAP:END--> in
guide/index.html, and prints a symbol -> key lookup used to check the exercise.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
KEYMAP = os.path.join(ROOT, "firmware/zmk-config/config/corne.keymap")
GEOM = os.path.join(ROOT, "cad/out/geometry.json")
GUIDE = os.path.join(ROOT, "guide/index.html")

sys.path.insert(0, os.path.join(ROOT, "firmware/zmk-config/scripts"))
import check_keymap as ck  # noqa: E402  (reuse the firmware agent's parser)

KP = {
    "TAB": "Tab", "BSPC": "⌫ Bksp", "LCTRL": "⌃ Ctrl", "LSHFT": "⇧ Shift", "ESC": "Esc",
    "LGUI": "⌘ Cmd", "LALT": "⌥ Opt", "SPACE": "Space", "RET": "⏎ Enter",
    "SEMI": ";", "SQT": "'", "COMMA": ",", "DOT": ".", "FSLH": "/", "GRAVE": "`",
    "EXCL": "!", "AT": "@", "HASH": "#", "DLLR": "$", "PRCNT": "%", "CARET": "^",
    "AMPS": "&amp;", "ASTRK": "*", "LPAR": "(", "RPAR": ")", "PIPE": "|", "TILDE": "~",
    "UNDER": "_", "PLUS": "+", "MINUS": "-", "EQUAL": "=", "LBRC": "{", "RBRC": "}",
    "LBKT": "[", "RBKT": "]", "BSLH": "\\", "DEL": "Del",
    "C_PREV": "⏮ Prev", "C_VOL_DN": "Vol −", "C_VOL_UP": "Vol +", "C_NEXT": "⏭ Next",
    "C_PP": "⏯ Play", "LEFT": "←", "DOWN": "↓", "UP": "↑", "RIGHT": "→",
    "C_BRI_DN": "Bri −", "C_BRI_UP": "Bri +", "HOME": "Home", "PG_DN": "PgDn",
    "PG_UP": "PgUp", "END": "End", "C_MUTE": "Mute",
    "LG(LS(N4))": "Scrn<small>⌘⇧4</small>", "LC(LG(Q))": "Lock<small>⌃⌘Q</small>",
}
for i in range(10):
    KP[f"N{i}"] = str(i)
for i in range(1, 13):
    KP[f"F{i}"] = f"F{i}"
for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    KP[c] = c
LAYER_NAMES = {"LOWER": "Lower", "RAISE": "Raise"}


def legend(b):
    """Return (html legend, css class)."""
    t = b[0]
    if t == "&kp":
        if b[1] not in KP:
            raise SystemExit(f"no legend for &kp {b[1]}")
        cls = "mod" if b[1] in ("LCTRL", "LSHFT", "LGUI", "LALT") else ""
        return KP[b[1]], cls
    if t == "&mo":
        return LAYER_NAMES[b[1]], "layer"
    if t == "&trans":
        return "", "trans"
    if t == "&none":
        return "", "none"
    if t == "&bootloader":
        return "Boot", "danger"
    if t == "&sys_reset":
        return "Reset", "danger"
    if t == "&studio_unlock":
        return "Studio", "sys"
    if t == "&bt":
        if b[1] == "BT_SEL":
            return f"BT{b[2]}<small>profile {int(b[2]) + 1}</small>", "sys"
        return {"BT_CLR": "BT Clr<small>this profile</small>",
                "BT_CLR_ALL": "BT Clr<small>all</small>"}[b[1]], "sys"
    if t == "&out":
        return {"OUT_USB": "USB", "OUT_BLE": "BLE", "OUT_TOG": "Out<small>toggle</small>"}[b[1]], "sys"
    if t == "&rgb_ug":
        return {"RGB_TOG": "RGB<small>on / off</small>", "RGB_EFF": "Eff +<small>next effect</small>",
                "RGB_EFR": "Eff −<small>prev effect</small>", "RGB_HUI": "Hue +", "RGB_HUD": "Hue −",
                "RGB_SAI": "Sat +", "RGB_SAD": "Sat −", "RGB_BRI": "Bri +<small>lights</small>",
                "RGB_BRD": "Bri −<small>lights</small>", "RGB_SPI": "Spd +<small>effect</small>",
                "RGB_SPD": "Spd −<small>effect</small>", "RGB_ON": "RGB on", "RGB_OFF": "RGB off"}[b[1]], "rgb"
    if t == "&ext_power":
        return {"EP_OFF": "VCC off<small>LEDs + OLED</small>", "EP_ON": "VCC on<small>then Reset</small>",
                "EP_TOG": "VCC<small>toggle</small>"}[b[1]], "danger"
    raise SystemExit(f"unhandled binding {b}")


def main():
    text = ck.strip_comments(open(KEYMAP).read())
    lays = ck.layers(text)
    assert len(lays) == 4, lays
    parsed = []
    for name, disp, body in lays:
        binds, probs = ck.parse_bindings(ck.tokenize(body), {})
        assert not probs and len(binds) == 42, (name, probs, len(binds))
        parsed.append((disp, binds))

    g = json.load(open(GEOM))
    kl = {(k["row"], k["col"]): k for k in g["keys_left"]}
    kr = {(k["row"], k["col"]): k for k in g["keys_right"]}
    # binding order: 3 rows x 12, then 6 thumbs (L c3 c4 c5, R c6 c7 c8)
    order = [(r, c) for r in range(3) for c in range(12)] + [(3, c) for c in range(3, 9)]
    pos = [(kl.get(rc) or kr.get(rc)) for rc in order]
    U = 19.0
    xs = [k["x"] for k in pos]
    ys = [k["y"] for k in pos]
    minx, maxx = min(xs) - U, max(xs) + U
    miny, maxy = min(ys) - U * 0.8, max(ys) + U * 1.2
    W, H = maxx - minx, maxy - miny

    base = parsed[0][1]
    hints = {"BASE": "No key held: plain QWERTY.",
             "LOWER": "Hold the <b>left</b> middle thumb (Lower). Numbers on top; each shifted symbol sits directly under its number. <b>{ }</b> on N / M, <b>[ ]</b> on , / . , <b>( )</b> on L / ;",
             "RAISE": "Hold the <b>right</b> middle thumb (Raise). Arrows on H J K L, F-keys on the left, media on the right.",
             "ADJ": "Hold <b>Lower + Raise</b> together. Bluetooth profiles, USB/BLE output, Boot/Reset (one copy per half: they act on the half you press), and the RGB lights on the right hand (both halves change together)."}
    out = ['<div class="keymap" id="keymap-diagram">']
    out.append('<div class="km-tabs" role="tablist">' + "".join(
        f'<button role="tab" data-layer="{i}"{" aria-selected=\"true\"" if i == 0 else ""}>{d}</button>'
        for i, (d, _) in enumerate(parsed)) + "</div>")
    for li, (disp, binds) in enumerate(parsed):
        out.append(f'<figure class="km-layer" data-layer="{li}"><figcaption><span class="km-name">{li} · {disp}</span> {hints[disp]}</figcaption>')
        out.append(f'<div class="km-board" style="aspect-ratio:{W:.1f}/{H:.1f}">')
        for b, k in zip(binds, pos):
            lg, cls = legend(b)
            held = False
            if cls == "trans":
                blg, _ = legend(base[pos.index(k)])
                lg = blg
                # the layer key you are holding
                if (disp == "LOWER" and blg == "Lower") or (disp == "RAISE" and blg == "Raise"):
                    held = True
                if disp == "ADJ" and blg in ("Lower", "Raise"):
                    held = True
            w = k["w"] * U - 1.6
            h = U - 1.6
            left = (k["x"] - minx - w / 2) / W * 100
            top = (k["y"] - miny - h / 2) / H * 100
            style = (f"left:{left:.2f}%;top:{top:.2f}%;width:{w / W * 100:.2f}%;"
                     f"height:{h / H * 100:.2f}%;transform:rotate({k['rot']:.0f}deg)")
            c = ["k"] + ([cls] if cls else []) + (["held"] if held else [])
            title = " ".join(b).replace('"', "'")
            out.append(f'<div class="{" ".join(c)}" style="{style}" title="{html.escape(title)}"><span>{lg}</span></div>')
        out.append("</div></figure>")
    out.append('<p class="km-legend"><span class="k-sw held"></span> the layer key you are holding '
               '<span class="k-sw trans"></span> transparent (falls through to Base) '
               '<span class="k-sw none"></span> does nothing '
               '<span class="k-sw danger"></span> boot / reset (this half), VCC power '
               '<span class="k-sw sys"></span> Bluetooth / output '
               '<span class="k-sw rgb"></span> RGB lights</p>')
    out.append("</div>")
    frag = "\n".join(out)

    page = open(GUIDE).read()
    new, n = re.subn(r"<!--KEYMAP:BEGIN-->.*?<!--KEYMAP:END-->",
                     "<!--KEYMAP:BEGIN-->\n" + frag.replace("\\", "\\\\") + "\n<!--KEYMAP:END-->", page, flags=re.S)
    if n != 1:
        raise SystemExit("markers not found in guide/index.html")
    open(GUIDE, "w").write(new)

    # print a lookup to check the exercise answers by hand
    names = ["L c%d" % c if c < 6 else "R c%d" % c for c in range(12)]
    for li, (disp, binds) in enumerate(parsed):
        for i, b in enumerate(binds[:36]):
            r, c = divmod(i, 12)
            print(f"{disp:6} row{r} col{c:2} base={' '.join(base[i]):12} -> {' '.join(b)}")
    print("keymap diagram written:", len(frag), "bytes")


if __name__ == "__main__":
    main()
