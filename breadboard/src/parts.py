"""Part drawings: breadboard, Arduino Uno R3, Pro Micro nRF52840, tactile button, 1N4148 diode,
0.91" OLED module, LiPo battery, slide switch, multimeter."""
from __future__ import annotations

from svglib import SVG, FONT, MONO, WIRE

ROWS_TOP = "abcde"
ROWS_BOT = "fghij"


class Breadboard:
    """Solderless breadboard drawn horizontally.

    Columns are numbered 1..ncols left->right. Rows a-e (top block) and f-j (bottom block).
    Inside one block, the 5 holes of the same column number are connected (a "strip").
    Rails: 'T+', 'T-' (top) and 'B-', 'B+' (bottom) run the full length.
    The gap e->f is 0.3 in (3 pitches), like a real board, so 0.3 in DIP parts and
    tactile buttons straddle it; 0.6 in boards (Pro Micro) sit in rows d and h.
    """

    def __init__(self, svg: SVG, x, y, ncols=30, p=14.0, rails=True):
        self.svg, self.x, self.y, self.n, self.p = svg, x, y, ncols, p
        self.rails = rails
        self.left_pad = 34
        self.y_tp = y + 18
        self.y_tn = self.y_tp + p
        self.y_a = self.y_tn + 2.6 * p if rails else y + 34
        self.row_y = {}
        for i, r in enumerate(ROWS_TOP):
            self.row_y[r] = self.y_a + i * p
        y_f = self.row_y["e"] + 3 * p
        for i, r in enumerate(ROWS_BOT):
            self.row_y[r] = y_f + i * p
        self.y_bn = self.row_y["j"] + 2.6 * p
        self.y_bp = self.y_bn + p
        self.w = self.left_pad * 2 + (ncols - 1) * p
        self.h = (self.y_bp + 18 - y) if rails else (self.row_y["j"] + 34 - y)
        self.row_y["T+"], self.row_y["T-"] = self.y_tp, self.y_tn
        self.row_y["B-"], self.row_y["B+"] = self.y_bn, self.y_bp

    def cx(self, col):
        return self.x + self.left_pad + (col - 1) * self.p

    def hole(self, col, row):
        if row in ("T+", "T-", "B+", "B-"):
            assert col % 6 != 0, f"rail hole at column {col} does not exist (gap)"
        return (self.cx(col), self.row_y[row])

    def draw(self, highlight_strips=()):
        s, p = self.svg, self.p
        s.rect(self.x + 3, self.y + 4, self.w, self.h, fill="#00000018", rx=10)
        s.rect(self.x, self.y, self.w, self.h, fill="#f4f1ea", stroke="#cfc8b8", sw=1.5, rx=10)
        # centre channel
        ych = (self.row_y["e"] + self.row_y["f"]) / 2
        s.rect(self.x + 6, ych - p * 0.55, self.w - 12, p * 1.1, fill="#e2ddd1", rx=3)
        # highlighted strips (light colour behind holes)
        for (col, block, color) in highlight_strips:
            rows = ROWS_TOP if block == "top" else ROWS_BOT
            y1 = self.row_y[rows[0]] - p * 0.45
            y2 = self.row_y[rows[-1]] + p * 0.45
            s.rect(self.cx(col) - p * 0.42, y1, p * 0.84, y2 - y1, fill=color, rx=4, extra='opacity="0.55"')
        if self.rails:
            s.line(self.x + 14, self.y_tp - p * 0.6, self.x + self.w - 14, self.y_tp - p * 0.6, "#d32f2f", 2)
            s.line(self.x + 14, self.y_tn + p * 0.6, self.x + self.w - 14, self.y_tn + p * 0.6, "#1565c0", 2)
            s.line(self.x + 14, self.y_bn - p * 0.6, self.x + self.w - 14, self.y_bn - p * 0.6, "#1565c0", 2)
            s.line(self.x + 14, self.y_bp + p * 0.6, self.x + self.w - 14, self.y_bp + p * 0.6, "#d32f2f", 2)
            for yy, sign, colr in ((self.y_tp, "+", "#d32f2f"), (self.y_tn, "−", "#1565c0"),
                                   (self.y_bn, "−", "#1565c0"), (self.y_bp, "+", "#d32f2f")):
                s.text(self.x + 12, yy + 5, sign, size=15, weight="bold", fill=colr, anchor="middle")
                s.text(self.x + self.w - 12, yy + 5, sign, size=15, weight="bold", fill=colr, anchor="middle")
                for c in range(1, self.n + 1):
                    if c % 6 == 0:
                        continue
                    self._hole(self.cx(c), yy)
        for r in ROWS_TOP + ROWS_BOT:
            yy = self.row_y[r]
            s.text(self.x + 15, yy + 4.5, r, size=12, anchor="middle", fill="#8a8170", family=MONO)
            s.text(self.x + self.w - 15, yy + 4.5, r, size=12, anchor="middle", fill="#8a8170", family=MONO)
            for c in range(1, self.n + 1):
                self._hole(self.cx(c), yy)
        for c in range(1, self.n + 1):
            if c == 1 or c % 5 == 0:
                s.text(self.cx(c), self.row_y["a"] - p * 0.85, str(c), size=11, anchor="middle",
                       fill="#8a8170", family=MONO)
                s.text(self.cx(c), self.row_y["j"] + p * 1.25, str(c), size=11, anchor="middle",
                       fill="#8a8170", family=MONO)

    def _hole(self, x, y):
        q = self.p * 0.36
        self.svg.rect(x - q / 2, y - q / 2, q, q, fill="#4b4740", rx=1)


# ---------------------------------------------------------------------------
class Uno:
    """Arduino Uno R3 (top view, USB on the left). Pin coordinates follow the R3 drawing
    (note the famous 0.16 in gap between D7 and D8)."""
    W, H = 68.58, 53.34
    TOP = {"SCL": 21.336, "SDA": 23.876, "AREF": 26.416, "GND_T": 28.956, "D13": 31.496, "D12": 34.036,
           "D11": 36.576, "D10": 39.116, "D9": 41.656, "D8": 44.196,
           "D7": 48.26, "D6": 50.8, "D5": 53.34, "D4": 55.88, "D3": 58.42, "D2": 60.96, "D1": 63.5, "D0": 66.04}
    BOT = {"NC": 27.94, "IOREF": 30.48, "RESET": 33.02, "3V3": 35.56, "5V": 38.10, "GND1": 40.64,
           "GND2": 43.18, "VIN": 45.72, "A0": 50.8, "A1": 53.34, "A2": 55.88, "A3": 58.42, "A4": 60.96,
           "A5": 63.5}
    LABEL = {"GND_T": "GND", "GND1": "GND", "GND2": "GND", "3V3": "3.3V", "D1": "TX→1", "D0": "RX←0"}

    def __init__(self, svg: SVG, x, y, p=14.0):
        self.svg, self.x, self.y = svg, x, y
        self.s = p / 2.54
        self.w, self.h = self.W * self.s, self.H * self.s

    def pin(self, name):
        if name in self.TOP:
            return (self.x + self.TOP[name] * self.s, self.y + 2.54 * self.s)
        return (self.x + self.BOT[name] * self.s, self.y + (self.H - 2.54) * self.s)

    def draw(self, used=()):
        s, k = self.svg, self.s
        x, y = self.x, self.y
        s.rect(x + 4, y + 5, self.w, self.h, fill="#00000022", rx=8)
        s.rect(x, y, self.w, self.h, fill="#0f7c8c", stroke="#0a5560", sw=2, rx=8)
        # USB-B and barrel jack
        s.rect(x - 6 * k, y + (self.H - 38.1 - 6) * k, 16 * k, 12 * k, fill="#c8ccd0", stroke="#7a7f85", sw=1.5, rx=2)
        s.rect(x - 2 * k, y + (self.H - 7.6 - 4.5) * k, 13 * k, 9 * k, fill="#222", stroke="#000", sw=1, rx=2)
        # chip
        s.rect(x + 28 * k, y + 22 * k, 34 * k, 9.5 * k, fill="#1d1d1d", stroke="#000", sw=1, rx=2)
        s.text(x + 45 * k, y + 28.2 * k, "ATmega328P", size=11, anchor="middle", fill="#bbb")
        s.text(x + 22 * k, y + 41 * k, "UNO R3", size=20, weight="bold", anchor="middle", fill="#e8f6f8")
        s.text(x + 22 * k, y + 47 * k, "(clone)", size=12, anchor="middle", fill="#bfe3e8")
        # headers
        for grp, ylev in ((self.TOP, 2.54), (self.BOT, self.H - 2.54)):
            xs = sorted(grp.values())
            # draw black header blocks in contiguous groups
            blocks, cur = [], [xs[0]]
            for v in xs[1:]:
                if v - cur[-1] < 2.7:
                    cur.append(v)
                else:
                    blocks.append(cur)
                    cur = [v]
            blocks.append(cur)
            for b in blocks:
                s.rect(x + (b[0] - 1.27) * k, y + (ylev - 1.27) * k, (b[-1] - b[0] + 2.54) * k, 2.54 * k,
                       fill="#151515", rx=1)
            for name, xv in grp.items():
                px, py = x + xv * k, y + ylev * k
                s.rect(px - 2.6, py - 2.6, 5.2, 5.2, fill="#555", rx=1)
                lab = self.LABEL.get(name, name)
                hi = name in used
                if grp is self.TOP:
                    s.text(px + 3.5, py + 9, lab, size=10 if not hi else 11, rotate=90,
                           fill="#ffffff" if hi else "#d4eef2", weight="bold" if hi else "normal")
                else:
                    s.text(px + 3.5, py - 9, lab, size=10 if not hi else 11, rotate=-90,
                           fill="#ffffff" if hi else "#d4eef2", weight="bold" if hi else "normal")
        s.text(x + 47 * k, y + 13.5 * k, "DIGITAL (PWM~)", size=10, anchor="middle", fill="#d4eef2")
        s.text(x + 36.8 * k, y + 39.5 * k, "POWER", size=10, anchor="middle", fill="#d4eef2")
        s.text(x + 57.2 * k, y + 39.5 * k, "ANALOG IN", size=10, anchor="middle", fill="#d4eef2")


# ---------------------------------------------------------------------------
class ProMicroNRF:
    """Pro Micro nRF52840 (nice!nano v2 compatible) lying on a breadboard, component side UP,
    USB-C pointing LEFT. Top pin row (in breadboard row d) and bottom pin row (row h).
    Pin order verified against nicekeyboards.com nice!nano v2 pinout image."""
    # component side up, USB at the top: left column = these, top->bottom
    LEFT_COL = ["1", "0", "GND", "GND", "2", "3", "4", "5", "6", "7", "8", "9"]
    LEFT_NRF = ["P0.06", "P0.08", "", "", "P0.17", "P0.20", "P0.22", "P0.24", "P1.00", "P0.11", "P1.04", "P1.06"]
    RIGHT_COL = ["RAW", "GND", "RST", "VCC", "21", "20", "19", "18", "15", "14", "16", "10"]
    RIGHT_NRF = ["=B+", "", "", "3.3V", "P0.31", "P0.29", "P0.02", "P1.15", "P1.13", "P1.11", "P0.10", "P0.09"]

    def __init__(self, bb: Breadboard, col0):
        self.bb, self.col0 = bb, col0
        # USB to the left => right column ends up on TOP row (d), left column on BOTTOM row (h)
        self.top = {name: col0 + i for i, name in enumerate(self.RIGHT_COL)}
        self.bot = {name: col0 + i for i, name in enumerate(self.LEFT_COL)}

    def pin(self, name, side=None):
        """Return (col, 'd'|'h') for a pin. GND exists on both sides -> give side='top'/'bot'."""
        if side == "top" or (side is None and name in self.top and name not in self.bot):
            return self.top[name], "d"
        if name == "GND" and side is None:
            side = "bot"
        idx = [i for i, n in enumerate(self.LEFT_COL) if n == name]
        return self.col0 + idx[0], "h"

    def draw(self):
        bb, s, p = self.bb, self.bb.svg, self.bb.p
        x0 = bb.cx(self.col0) - p * 1.7
        x1 = bb.cx(self.col0 + 11) + p * 0.75
        yt = bb.row_y["d"] - p * 0.75
        yb = bb.row_y["h"] + p * 0.75
        s.rect(x0 + 3, yt + 4, x1 - x0, yb - yt, fill="#00000030", rx=5)
        s.rect(x0, yt, x1 - x0, yb - yt, fill="#1b1b1f", stroke="#000", sw=1.5, rx=5)
        # USB-C
        s.rect(x0 - p * 0.9, (yt + yb) / 2 - p * 0.65, p * 1.9, p * 1.3, fill="#c9cdd2", stroke="#777", sw=1.2, rx=4)
        s.text(x0 - p * 1.1, (yt + yb) / 2 + 4, "USB-C", size=11, anchor="end", fill="#333", weight="bold")
        # battery pads B+ (top, above RAW) and B- (bottom, above pin 1)
        for (yy, lab, col) in ((bb.row_y["d"], "B+", "#e53935"), (bb.row_y["h"], "B−", "#1e88e5")):
            bx = bb.cx(self.col0) - p
            s.circle(bx, yy, 3.6, fill="#d4af37", stroke="#7a5f00", sw=1)
            s.text(bx - 1, yy + (16 if lab == "B+" else -9), lab, size=10, anchor="middle", fill=col, weight="bold")
        # chip + antenna
        cx = bb.cx(self.col0 + 7)
        s.rect(cx - p * 1.4, (yt + yb) / 2 - p * 1.4, p * 2.8, p * 2.8, fill="#2c2c33", stroke="#555", sw=1)
        s.text(cx, (yt + yb) / 2 + 4, "nRF52840", size=10, anchor="middle", fill="#aaa")
        s.rect(bb.cx(self.col0 + 10.6), yt + p * 0.9, p * 0.9, yb - yt - p * 1.8, fill="#3a3a44", rx=2)
        s.text(bb.cx(self.col0 + 11.05), (yt + yb) / 2 + 3, "ant.", size=9, anchor="middle", fill="#999",
               rotate=-90)
        # pins + labels
        for name, col in self.top.items():
            px, py = bb.hole(col, "d")
            s.circle(px, py, 4.2, fill="#d4af37", stroke="#7a5f00", sw=1)
            s.text(px + 3.5, py + 9, name, size=10, anchor="start", fill="#f0f0f0", weight="bold", rotate=90)
        for i, (name, col) in enumerate(zip(self.LEFT_COL, range(self.col0, self.col0 + 12))):
            px, py = bb.hole(col, "h")
            s.circle(px, py, 4.2, fill="#d4af37", stroke="#7a5f00", sw=1)
            s.text(px + 3.5, py - 9, name, size=10, anchor="start", fill="#f0f0f0", weight="bold", rotate=-90)
        s.text((x0 + x1) / 2 - p * 2.2, (yt + yb) / 2 + 4, "Pro Micro", size=10, anchor="middle", fill="#ddd")


# ---------------------------------------------------------------------------
def tact_button(bb: Breadboard, col, label=None, glow=None, label_below=False, label_size=13, label_pos="above"):
    """6x6 mm 4-leg tactile button straddling the channel: legs at (col,e) (col+2,e) (col,f) (col+2,f).
    Wire it DIAGONALLY (top-left strip <-> bottom-right strip) - that pair is always switched."""
    s, p = bb.svg, bb.p
    xl, xr = bb.cx(col), bb.cx(col + 2)
    ye, yf = bb.row_y["e"], bb.row_y["f"]
    pad = p * 0.35
    if glow:
        s.rect(xl - pad - 7, ye - pad - 7, (xr - xl) + 2 * pad + 14, (yf - ye) + 2 * pad + 14,
               fill=glow, rx=10, extra='opacity="0.55"')
    for (lx, ly) in ((xl, ye), (xr, ye), (xl, yf), (xr, yf)):
        s.rect(lx - 2.5, ly - 2.5, 5, 5, fill="#9e9e9e", stroke="#555", sw=0.8)
    s.rect(xl - pad, ye - pad + 2, (xr - xl) + 2 * pad, (yf - ye) + 2 * pad - 4, fill="#3b3f45",
           stroke="#1d1f22", sw=1.2, rx=3)
    s.circle((xl + xr) / 2, (ye + yf) / 2, p * 0.85, fill="#151515", stroke="#000", sw=1)
    s.circle((xl + xr) / 2 - 2, (ye + yf) / 2 - 2, p * 0.3, fill="#ffffff22")
    if label and label_pos == "channel":
        s.text(xr + p * 0.55, (ye + yf) / 2 + label_size * 0.36, label, size=label_size, weight="bold",
               fill="#14213d")
    elif label:
        ly = (yf + p * 1.35) if label_below else (ye - p * 0.95)
        s.text((xl + xr) / 2, ly + 4, label, size=label_size, anchor="middle", weight="bold", fill="#14213d",
               extra='paint-order="stroke" stroke="#f4f1ea" stroke-width="4"')
    return (xl, ye), (xr, yf)


def diode_h(bb: Breadboard, anode, cathode, label=None):
    """1N4148 through-hole diode lying flat between two holes on the same row.
    anode/cathode = (col,row). The black band is drawn at the cathode end."""
    s, p = bb.svg, bb.p
    (ax, ay), (kx, ky) = bb.hole(*anode), bb.hole(*cathode)
    s.line(ax, ay, kx, ky, stroke="#9a9a9a", sw=2.2)
    mx = (ax + kx) / 2
    L = min(abs(kx - ax) * 0.62, p * 2.2)
    d = 1 if kx > ax else -1
    bx0, bx1 = mx - L / 2, mx + L / 2
    s.rect(min(bx0, bx1), ay - 5.5, L, 11, fill="#e8732c", stroke="#8a3c0c", sw=1.2, rx=4.5,
           extra='opacity="0.95"')
    band_x = (bx1 - 5) if d > 0 else (bx0 + 1)
    s.rect(band_x, ay - 5.5, 4.5, 11, fill="#111")
    for (x, y) in ((ax, ay), (kx, ky)):
        s.rect(x - 2.5, y - 2.5, 5, 5, fill="#b0b0b0", stroke="#555", sw=0.8)
    if label:
        s.text(mx, ay + 18, label, size=11, anchor="middle", fill="#5a2a08", weight="bold",
               extra='paint-order="stroke" stroke="#f4f1ea" stroke-width="3"')


def diode_symbol(svg: SVG, x1, y, x2, color="#222", sw=2.2, label=None, size=22):
    """Schematic diode, anode at x1, cathode at x2 (horizontal)."""
    mx = (x1 + x2) / 2
    d = 1 if x2 > x1 else -1
    h = size / 2
    svg.line(x1, y, mx - d * h, y, color, sw)
    svg.line(mx + d * h, y, x2, y, color, sw)
    svg.poly([(mx - d * h, y - h), (mx - d * h, y + h), (mx + d * h, y)], fill=color, stroke=color, sw=1)
    svg.line(mx + d * h, y - h, mx + d * h, y + h, color, sw + 0.8)
    if label:
        svg.text(mx, y - h - 6, label, size=13, anchor="middle", fill=color)


def diode_symbol_v(svg: SVG, x, y1, y2, color="#222", sw=2.2, size=18):
    """Vertical schematic diode, anode at y1, cathode at y2."""
    my = (y1 + y2) / 2
    d = 1 if y2 > y1 else -1
    h = size / 2
    svg.line(x, y1, x, my - d * h, color, sw)
    svg.line(x, my + d * h, x, y2, color, sw)
    svg.poly([(x - h, my - d * h), (x + h, my - d * h), (x, my + d * h)], fill=color, stroke=color, sw=1)
    svg.line(x - h, my + d * h, x + h, my + d * h, color, sw + 0.8)


def oled_module(svg: SVG, pin_xy, p, labels=("GND", "VCC", "SCL", "SDA"), direction="up", title=True):
    """0.91 in 128x32 I2C module. pin_xy = list of 4 hole centres (left->right) where the header pins go.
    direction: which way the glass extends from the header row."""
    xs = [q[0] for q in pin_xy]
    y = pin_xy[0][1]
    w = 12.0 * p / 2.54
    L = 38.0 * p / 2.54
    cx = (xs[0] + xs[-1]) / 2
    x0 = cx - w / 2
    if direction == "up":
        y0, y1 = y - L + p * 0.6, y + p * 0.6
    else:
        y0, y1 = y - p * 0.6, y + L - p * 0.6
    svg.rect(x0 + 3, y0 + 4, w, y1 - y0, fill="#00000030", rx=3)
    svg.rect(x0, y0, w, y1 - y0, fill="#1f4fa3", stroke="#0d2d66", sw=1.5, rx=3)
    gy0 = y0 + p * 2.2 if direction == "up" else y0 + p * 2.6
    gy1 = y1 - p * 2.6 if direction == "up" else y1 - p * 2.2
    svg.rect(x0 + 3, gy0, w - 6, gy1 - gy0, fill="#0b0b0b", stroke="#333", sw=1, rx=2)
    svg.text(cx, (gy0 + gy1) / 2, "0.91\" OLED", size=11, anchor="middle", fill="#7fb2ff", rotate=-90)
    svg.text(cx + 13, (gy0 + gy1) / 2, "128×32 SSD1306", size=9, anchor="middle", fill="#5d8fd8", rotate=-90)
    for (px, py), lab in zip(pin_xy, labels):
        svg.rect(px - 3, py - 3, 6, 6, fill="#d4af37", stroke="#7a5f00", sw=1)
        if direction == "up":
            svg.text(px + 3.5, py - 9, lab, size=10, anchor="start", fill="#ffffff", weight="bold", rotate=-90)
        else:
            svg.text(px + 3.5, py + 9, lab, size=10, anchor="start", fill="#ffffff", weight="bold", rotate=90)
    return (x0, y0, w, y1 - y0)


def lipo(svg: SVG, x, y, w=150, h=95, label="3.7 V LiPo  (protected)\n~400 mAh  e.g. 402035"):
    svg.rect(x + 3, y + 4, w, h, fill="#00000025", rx=8)
    svg.rect(x, y, w, h, fill="#cfd8dc", stroke="#78909c", sw=2, rx=8)
    svg.rect(x + w - 22, y + 8, 16, h - 16, fill="#ffca28", stroke="#c79a00", sw=1, rx=3)
    svg.text(x + w - 14, y + h / 2, "PCM", size=10, anchor="middle", rotate=-90, fill="#5d4500", weight="bold")
    for i, ln in enumerate(label.split("\n")):
        svg.text(x + (w - 22) / 2, y + h / 2 - 6 + i * 17, ln, size=12.5, anchor="middle", fill="#263238",
                 weight="bold" if i == 0 else "normal")
    return (x + w, y + h * 0.35), (x + w, y + h * 0.65)  # red lead start, black lead start


def jst_ph(svg: SVG, x, y, male=True, label="JST-PH 2.0"):
    """2-pin JST-PH plug/socket drawn as a small white block; returns pin centres (top,bottom)."""
    svg.rect(x, y - 14, 22, 28, fill="#f5f5f0", stroke="#888", sw=1.5, rx=2)
    svg.rect(x + (14 if male else 2), y - 10, 6, 20, fill="#e0e0d8", stroke="#aaa", sw=0.8)
    if label:
        svg.text(x + 11, y + 28, label, size=11, anchor="middle", fill="#444")
    return (x + 11, y - 6), (x + 11, y + 6)


def slide_switch(svg: SVG, x, y, on_side="left", scale=1.0, label=True):
    """SPDT slide switch seen from the top; 3 pins (left, middle=COMMON, right)."""
    k = scale
    w, h = 64 * k, 26 * k
    svg.rect(x - w / 2 + 2, y - h / 2 + 3, w, h, fill="#00000025", rx=3)
    svg.rect(x - w / 2, y - h / 2, w, h, fill="#b0bec5", stroke="#546e7a", sw=1.5, rx=3)
    kx = x - 13 * k if on_side == "left" else x + 13 * k
    svg.rect(kx - 9 * k, y - 8 * k, 18 * k, 16 * k, fill="#37474f", stroke="#111", sw=1, rx=2)
    pins = []
    for dx in (-20, 0, 20):
        px = x + dx * k
        svg.rect(px - 3 * k, y + h / 2, 6 * k, 14 * k, fill="#bdbdbd", stroke="#666", sw=1)
        pins.append((px, y + h / 2 + 14 * k))
    if label:
        svg.text(x - 20 * k, y + h / 2 + 30 * k, "1", size=12, anchor="middle", fill="#333")
        svg.text(x, y + h / 2 + 30 * k, "COM", size=12, anchor="middle", fill="#333", weight="bold")
        svg.text(x + 20 * k, y + h / 2 + 30 * k, "3", size=12, anchor="middle", fill="#333")
    return pins


def multimeter(svg: SVG, x, y, reading="4.05", mode="V⎓", dial_label="20 V ⎓", scale=1.0, beep=False):
    """Simple digital multimeter. Returns (red_jack, black_jack) coordinates."""
    k = scale
    w, h = 170 * k, 270 * k
    svg.rect(x + 4, y + 5, w, h, fill="#00000030", rx=16 * k)
    svg.rect(x, y, w, h, fill="#f9a825", stroke="#8a5d00", sw=2, rx=16 * k)
    svg.rect(x + 12 * k, y + 12 * k, w - 24 * k, h - 24 * k, fill="#2b2b2b", rx=10 * k)
    svg.rect(x + 24 * k, y + 24 * k, w - 48 * k, 58 * k, fill="#c5d9b0", stroke="#6b7f55", sw=1.5, rx=4)
    svg.text(x + w - 32 * k, y + 68 * k, reading, size=34 * k, anchor="end", family=MONO, weight="bold",
             fill="#1d2a12")
    svg.text(x + 32 * k, y + 40 * k, mode, size=12 * k, fill="#1d2a12", weight="bold")
    if beep:
        svg.text(x + 32 * k, y + 74 * k, "♪ BEEP", size=12 * k, fill="#1d2a12", weight="bold")
    # dial
    cx, cy = x + w / 2, y + 150 * k
    svg.circle(cx, cy, 42 * k, fill="#444", stroke="#111", sw=2)
    svg.circle(cx, cy, 30 * k, fill="#666", stroke="#222", sw=1.5)
    svg.line(cx, cy, cx, cy - 40 * k, stroke="#fff", sw=4 * k)
    svg.text(cx, cy - 50 * k, dial_label, size=13 * k, anchor="middle", fill="#fff", weight="bold")
    # jacks
    jy = y + 232 * k
    jacks = {}
    for name, dx, col in (("COM", -42, "#111"), ("VΩ", 0, "#c62828"), ("10A", 42, "#c62828")):
        jx = cx + dx * k
        svg.circle(jx, jy, 10 * k, fill=col, stroke="#777", sw=2)
        svg.circle(jx, jy, 4 * k, fill="#000")
        svg.text(jx, jy + 24 * k, name, size=11 * k, anchor="middle", fill="#fff")
        jacks[name] = (jx, jy)
    return jacks["VΩ"], jacks["COM"]


def probe(svg: SVG, jack, tip, color="red"):
    fill, outline = WIRE[color]
    (x1, y1), (x2, y2) = jack, tip
    d = f"M {x1:.1f} {y1:.1f} C {x1:.1f} {y1 + 90:.1f} {x2:.1f} {y2 + 110:.1f} {x2:.1f} {y2 + 40:.1f}"
    svg.path(d, stroke=outline, sw=7)
    svg.path(d, stroke=fill, sw=5)
    svg.rect(x2 - 6, y2 + 12, 12, 34, fill=fill, stroke=outline, sw=1.5, rx=4)
    svg.line(x2, y2 + 12, x2, y2, stroke="#bbb", sw=3)
