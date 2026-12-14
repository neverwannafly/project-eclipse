"""Assemble render/out/turntable/frame_XX.png into an animated GIF (12 fps, loops)."""
import sys
from pathlib import Path
from PIL import Image

src, dst = Path(sys.argv[1]), sys.argv[2]
frames = [Image.open(p).convert("RGB").resize((640, 360), Image.LANCZOS) for p in sorted(src.glob("frame_*.png"))]
pal = frames[0].quantize(colors=160, method=Image.Quantize.MEDIANCUT)
q = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
q[0].save(dst, save_all=True, append_images=q[1:], duration=83, loop=0, optimize=True)
print("gif:", dst, len(q), "frames")
