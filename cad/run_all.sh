#!/bin/sh
# Regenerate every CAD output, from a fresh clone.   Usage:  sh cad/run_all.sh
#
# What it does (and installs):
#   1. If cad/vendor/crkbd-v3 is missing: git clone --depth 1 --branch v3-final foostan/crkbd (~40 MB).
#   2. If cad/.venv is missing: needs `uv` (https://docs.astral.sh/uv/; `brew install uv`).
#      uv downloads a private Python 3.12 and installs cad/requirements.txt into cad/.venv
#      (~1.4 GB on disk, mostly the OpenCascade CAD kernel; 2-5 min on a good connection).
#      Nothing is installed outside cad/.
#   3. Builds both header-stack variants of the Rev C case into cad/out/standard-headers/ and cad/out/lowprofile/,
#      and the option A sandwich parts into cad/out/sandwich/,
#      and copies the recommended one's geometry.json / assembly.* / fit / drawings to cad/out/.
#   About 1.5 minutes on an Apple-silicon Mac after the first install.
# Custom heights:  ECLIPSE_CTRL_SOCKET_H=7.2 ECLIPSE_OLED_H=10.6 sh cad/run_all.sh  -> cad/out/custom-ctrl7.2-oled10.6/
set -e
cd "$(dirname "$0")"
if [ ! -f vendor/crkbd-v3/corne-cherry/pcb/corne-cherry.kicad_pcb ]; then
  mkdir -p vendor
  git clone --depth 1 --branch v3-final https://github.com/foostan/crkbd vendor/crkbd-v3
fi
if [ ! -x .venv/bin/python ]; then
  command -v uv >/dev/null 2>&1 || { echo "Please install uv first: brew install uv"; exit 1; }
  uv venv --python 3.12 .venv
  VIRTUAL_ENV=.venv uv pip install -r requirements.txt
fi
PY=.venv/bin/python
build_one() {
  $PY src/layout.py        # geometry.json
  $PY src/build.py         # STEP / STL / DXF
  $PY src/assembly.py      # assembly.glb, assembly.json, assembly/*.stl
  $PY src/drawings.py      # fit-L/R.svg, drawings/*.svg
  $PY src/render.py        # previews/*.png
  $PY src/verify.py        # verify-report.json
  [ -n "$ECLIPSE_VARIANT" ] && cp out/PRINT-CARD.md out/LASER-CARD.md "out/$ECLIPSE_VARIANT/" || true
}
if [ -n "$ECLIPSE_CTRL_SOCKET_H$ECLIPSE_OLED_H" ]; then
  build_one
  exit 0
fi
for v in standard-headers lowprofile; do
  echo "=== variant $v ==="
  ECLIPSE_VARIANT=$v build_one
done
# convenience copies of the RECOMMENDED variant at the top of out/ (other agents read these)
R=out/standard-headers
cp $R/geometry.json $R/assembly.glb $R/assembly.json $R/fit-L.svg $R/fit-R.svg $R/verify-report.json out/
rm -rf out/assembly out/drawings && cp -R $R/assembly $R/drawings out/
$PY - <<'PYEOF'
import json
p = "out/assembly.json"; d = json.load(open(p))
for q in d["parts"]: q["file"] = "standard-headers/" + q["file"]
d["note"] += " Top-level copy: file paths are relative to cad/out/."
json.dump(d, open(p, "w"), indent=1)
PYEOF
echo "=== option A: sandwich (no printed case) ==="
$PY src/sandwich.py      # out/sandwich/: bottom/switch plate + OLED cover DXFs, printed stops/holder, GLB, checks
cp out/PRINT-CARD.md out/LASER-CARD.md out/sandwich/
echo "done: out/standard-headers (recommended Rev C), out/lowprofile, out/sandwich (option A)"
