"""Join render/out/rgb-effects/frame_XX.png into rgb-effects.gif with a small caption per effect.

usage: make_effects_gif.py <frames dir> <labels.txt> <out.gif>
labels.txt: one caption per frame, same order as the frames.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

src, labels, dst = Path(sys.argv[1]), Path(sys.argv[2]).read_text().splitlines(), sys.argv[3]
paths = sorted(src.glob("frame_*.png"))
assert len(paths) == len(labels), (len(paths), len(labels))
W, H = 576, 324
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 17)
except OSError:
    font = ImageFont.load_default()
frames = []
for p, text in zip(paths, labels):
    im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    tw = d.textlength(text, font=font)
    d.rounded_rectangle((14, H - 44, 14 + tw + 22, H - 14), radius=9, fill=(10, 10, 12, 170))
    d.text((25, H - 38), text, font=font, fill=(236, 233, 228))
    frames.append(im)
pal = Image.new("RGB", (W, H * 4))
for i, k in enumerate(range(0, len(frames), max(1, len(frames) // 4))):
    if i < 4:
        pal.paste(frames[k], (0, H * i))
pal = pal.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
q[0].save(dst, save_all=True, append_images=q[1:], duration=100, loop=0, optimize=True)
print("gif:", dst, len(q), "frames")
