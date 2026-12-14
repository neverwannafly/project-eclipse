#!/usr/bin/env python3
"""Render every breadboard/diagrams/*.svg to breadboard/diagrams/png/*.png with headless Chrome."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.normpath(os.path.join(HERE, "..", "diagrams"))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
os.makedirs(os.path.join(D, "png"), exist_ok=True)
only = sys.argv[1:]
for f in sorted(os.listdir(D)):
    if not f.endswith(".svg") or (only and not any(f.startswith(o) for o in only)):
        continue
    src = os.path.join(D, f)
    head = open(src, encoding="utf-8").read(400)
    w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', head).groups())
    out = os.path.join(D, "png", f[:-4] + ".png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={w},{h}", f"--screenshot={out}", "file://" + src],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print("png", out)
