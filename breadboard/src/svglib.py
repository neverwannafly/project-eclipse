"""Tiny hand-rolled SVG helpers for the Project Eclipse 42 breadboard diagrams.

Pure python (no dependencies) so it runs on the stock macOS python3.
Everything is drawn in pixels; the breadboard pitch (0.1 in) is a parameter.
"""
from __future__ import annotations

import html
import math

FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"
MONO = "Menlo, Consolas, monospace"

# Wire colours (name -> (fill, outline)).  Names are what the beginner reads in the pin table.
WIRE = {
    "red": ("#e53935", "#8e1b18"),
    "black": ("#37474f", "#0d1316"),
    "yellow": ("#fdd835", "#9a8200"),
    "orange": ("#fb8c00", "#8a4b00"),
    "green": ("#43a047", "#1b5e20"),
    "blue": ("#1e88e5", "#0b4b86"),
    "purple": ("#8e24aa", "#4a0f5a"),
    "white": ("#f5f5f5", "#7d7d7d"),
    "brown": ("#8d6e63", "#4e342e"),
    "cyan": ("#00acc1", "#005f6b"),
    "pink": ("#ec407a", "#880e4f"),
    "grey": ("#9e9e9e", "#555555"),
}


def esc(s) -> str:
    return html.escape(str(s), quote=True)


class SVG:
    def __init__(self, w: int, h: int, title: str = "", bg: str = "#fbfaf6"):
        self.w, self.h = w, h
        self.title = title
        self.items: list[str] = []
        self.defs: list[str] = []
        self.bg = bg

    # ---- primitives -------------------------------------------------
    def add(self, s: str):
        self.items.append(s)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, rx=0, extra=""):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def circle(self, x, y, r, fill="none", stroke="none", sw=1, extra=""):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}" {extra}/>')

    def line(self, x1, y1, x2, y2, stroke="#000", sw=1, extra=""):
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="round" {extra}/>')

    def path(self, d, fill="none", stroke="#000", sw=1, extra=""):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')

    def poly(self, pts, fill="none", stroke="#000", sw=1, extra="", close=True):
        d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")
        self.path(d, fill, stroke, sw, extra)

    def text(self, x, y, s, size=15, anchor="start", weight="normal", fill="#1f2328",
             family=FONT, rotate=None, italic=False, extra=""):
        rot = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate is not None else ""
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" '
                 f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}"{st}{rot} {extra}>{esc(s)}</text>')

    def mtext(self, x, y, lines, size=15, lh=None, **kw):
        """Multi-line text. Lines starting with '**' are bold."""
        lh = lh or size * 1.35
        for i, ln in enumerate(lines):
            weight = kw.pop("weight", None) if False else None
            if ln.startswith("**"):
                self.text(x, y + i * lh, ln[2:], size=size, weight="bold", **kw)
            else:
                self.text(x, y + i * lh, ln, size=size, **kw)
        return y + len(lines) * lh

    def label_box(self, x, y, s, size=14, fill="#ffffff", stroke="#333", color="#111",
                  anchor="middle", weight="bold", pad=5):
        w = len(s) * size * 0.58 + pad * 2
        h = size + pad * 1.6
        if anchor == "middle":
            bx = x - w / 2
        elif anchor == "start":
            bx = x
        else:
            bx = x - w
        self.rect(bx, y - h / 2, w, h, fill=fill, stroke=stroke, sw=1.2, rx=4)
        self.text(bx + w / 2, y + size * 0.36, s, size=size, anchor="middle", weight=weight, fill=color)
        return w, h

    def arrow(self, x1, y1, x2, y2, color="#c62828", sw=2.5, head=10):
        self.line(x1, y1, x2, y2, stroke=color, sw=sw)
        a = math.atan2(y2 - y1, x2 - x1)
        p1 = (x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
        p2 = (x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
        self.poly([(x2, y2), p1, p2], fill=color, stroke=color, sw=1)

    def group_open(self, transform=""):
        self.add(f'<g transform="{transform}">')

    def group_close(self):
        self.add("</g>")

    # ---- composite ----------------------------------------------------
    def title_block(self, title, subtitle=None, number=None):
        self.rect(0, 0, self.w, 64, fill="#14213d")
        t = f"{number}  {title}" if number else title
        self.text(28, 41, t, size=26, weight="bold", fill="#ffffff")
        if subtitle:
            self.text(self.w - 28, 40, subtitle, size=15, anchor="end", fill="#c9d3ea")

    def table(self, x, y, headers, rows, widths, size=14, row_h=26, swatch_col=None, title=None,
              header_fill="#14213d"):
        """Simple table. rows: list of lists of strings. swatch_col: index whose value is a WIRE colour
        name -> draws a coloured swatch before the text."""
        if title:
            self.text(x, y - 10, title, size=size + 3, weight="bold")
        tw = sum(widths)
        self.rect(x, y, tw, row_h, fill=header_fill, rx=0)
        cx = x
        for h, w in zip(headers, widths):
            self.text(cx + 8, y + row_h * 0.68, h, size=size, weight="bold", fill="#fff")
            cx += w
        for r, row in enumerate(rows):
            ry = y + row_h * (r + 1)
            self.rect(x, ry, tw, row_h, fill="#ffffff" if r % 2 == 0 else "#f1f3f7", stroke="#d5d9e0", sw=0.8)
            cx = x
            for c, (val, w) in enumerate(zip(row, widths)):
                tx = cx + 8
                if swatch_col is not None and c == swatch_col and val in WIRE:
                    f, o = WIRE[val]
                    self.rect(cx + 8, ry + row_h / 2 - 6, 22, 12, fill=f, stroke=o, sw=1.2, rx=3)
                    tx = cx + 36
                bold = isinstance(val, str) and val.startswith("**")
                v = val[2:] if bold else val
                self.text(tx, ry + row_h * 0.68, v, size=size, weight="bold" if bold else "normal")
                cx += w
        self.rect(x, y, tw, row_h * (len(rows) + 1), stroke="#9aa3b2", sw=1)
        return y + row_h * (len(rows) + 1)

    def note_box(self, x, y, w, lines, title=None, size=14, fill="#fff8e1", stroke="#f9a825", lh=None,
                 title_color="#7a5200"):
        lh = lh or size * 1.4
        h = (len(lines) + (1 if title else 0)) * lh + 18
        self.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.5, rx=8)
        ty = y + 12 + size
        if title:
            self.text(x + 12, ty, title, size=size + 1, weight="bold", fill=title_color)
            ty += lh
        for ln in lines:
            bold = ln.startswith("**")
            self.text(x + 12, ty, ln[2:] if bold else ln, size=size, weight="bold" if bold else "normal")
            ty += lh
        return y + h

    def save(self, path):
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}">',
               f"<title>{esc(self.title)}</title>"]
        if self.defs:
            out.append("<defs>" + "".join(self.defs) + "</defs>")
        out.append(f'<rect width="{self.w}" height="{self.h}" fill="{self.bg}"/>')
        out.extend(self.items)
        out.append("</svg>")
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(out))


# ---------------------------------------------------------------------------
# wires
# ---------------------------------------------------------------------------

def wire(svg: SVG, pts, color="red", sw=5.0, smooth=True, end_dots=True):
    """Jumper wire through a list of points (pixel coords). Rounded corners."""
    fill, outline = WIRE[color]
    d = _rounded_path(pts, 10) if smooth else "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    svg.path(d, stroke=outline, sw=sw + 2.4)
    svg.path(d, stroke=fill, sw=sw)
    if end_dots:
        for (x, y) in (pts[0], pts[-1]):
            svg.rect(x - 3.6, y - 3.6, 7.2, 7.2, fill="#c0c0c0", stroke="#555", sw=1, rx=1.5)


def arc_wire(svg: SVG, a, b, color="red", bulge=-40, sw=5.0):
    """Curved jumper between two holes; bulge<0 = curve upward."""
    (x1, y1), (x2, y2) = a, b
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + bulge
    fill, outline = WIRE[color]
    d = f"M {x1:.1f} {y1:.1f} C {x1:.1f} {my:.1f} {x2:.1f} {my:.1f} {x2:.1f} {y2:.1f}"
    svg.path(d, stroke=outline, sw=sw + 2.4)
    svg.path(d, stroke=fill, sw=sw)
    for (x, y) in (a, b):
        svg.rect(x - 3.6, y - 3.6, 7.2, 7.2, fill="#c0c0c0", stroke="#555", sw=1, rx=1.5)


def _rounded_path(pts, r):
    if len(pts) < 3:
        return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1 = math.hypot(x1 - x0, y1 - y0) or 1
        l2 = math.hypot(x2 - x1, y2 - y1) or 1
        rr = min(r, l1 / 2, l2 / 2)
        ax, ay = x1 - (x1 - x0) / l1 * rr, y1 - (y1 - y0) / l1 * rr
        bx, by = x1 + (x2 - x1) / l2 * rr, y1 + (y2 - y1) / l2 * rr
        d += f" L {ax:.1f} {ay:.1f} Q {x1:.1f} {y1:.1f} {bx:.1f} {by:.1f}"
    d += f" L {pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    return d
