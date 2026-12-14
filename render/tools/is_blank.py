"""Exit 0 if a screenshot is the un-started page (flat #2a2420 loading background), else 1."""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB")
w, h = im.size
strip = im.crop((int(w * 0.2), int(h * 0.4), int(w * 0.35), int(h * 0.6))).resize((40, 40))
px = [strip.getpixel((x, y)) for y in range(40) for x in range(40)]
flat = sum(1 for p in px if abs(p[0] - 42) + abs(p[1] - 36) + abs(p[2] - 32) <= 6) / len(px)
sys.exit(0 if flat > 0.6 else 1)
