#!/usr/bin/env python3
"""Check the C compositor output (stdin) against the Python HUD + rotation."""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "animations", "src"))
import hud  # noqa: E402

FR = os.path.join(HERE, "..", "animations", "frames")


def load(name, i):
    return (np.array(Image.open(os.path.join(FR, f"{name}_{i:02d}.png")).convert("L")) > 127).astype(np.uint8)


def expected(name, i, level, text, flip):
    a = load(name, i)

    def setpx(x, y):
        if 0 <= x < 32 and 0 <= y < 128:
            a[y, x] = 1

    def clear(y0, y1):
        a[y0:y1 + 1, :] = 0

    hud.draw_hud(setpx, clear, level, text)
    land = np.zeros((32, 128), dtype=np.uint8)
    for py in range(128):
        for px in range(32):
            if a[py, px]:
                if flip:
                    land[px, 127 - py] = 1
                else:
                    land[31 - px, py] = 1
    return np.packbits(land, axis=1).tobytes().hex()


cases = [("rocket", 24, 87, "BASE", 0), ("planet", 24, 100, "LINK", 1),
         ("rocket", 1, None, "lower", 0), ("planet", 1, 5, "WAITING", 0)]
lines = [l.strip() for l in sys.stdin if l.strip() and not l.startswith("#")]
k = 0
bad = 0
for name, n, level, text, flip in cases:
    for i in range(n):
        if lines[k] != expected(name, i, level, text, flip):
            print(f"MISMATCH {name} frame {i} hud={level},{text} flip={flip}")
            bad += 1
        k += 1
print(f"compared {k} frames: {'all match' if not bad else f'{bad} mismatches'}")
sys.exit(1 if bad else 0)
