#!/bin/sh
# Re-make every static render in render/out/ by driving the demo in headless Chrome.
# Starts its own python3 http.server on 127.0.0.1:$PORT and stops it again at the end.
# ONLY=stills|turntable|effects runs one part.
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"
PORT=${PORT:-8653}
OUT="$R/out"; mkdir -p "$OUT/turntable" "$OUT/rgb-effects"
python3 "$R/tools/build.py"
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$R/demo" >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT
sleep 1
U="http://127.0.0.1:$PORT/index-modules.html?shot=1"
S="$R/tools/shoot.sh"
PIDS=""
bg() { sh "$S" "$@" & PIDS="$PIDS $!"; }
waitall() { for p in $PIDS; do wait $p; done; PIDS=""; }
F="w=1920&h=1080"
if [ -z "$ONLY" ] || [ "$ONLY" = stills ]; then
# Rev C. Lights = firmware defaults (solid, hue 200, 10 %) unless noted.
bg "$U&view=hero&$F"                              "$OUT/hero.png" 1920 1080
bg "$U&view=hero-dark&$F&frame=6"                 "$OUT/hero-dark.png" 1920 1080
bg "$U&view=hero-rgb&effect=swirl&bri=20&t=0.8&frame=9&$F" "$OUT/hero-rgb.png" 1920 1080
waitall
bg "$U&view=top&$F"                               "$OUT/top.png" 1920 1080
bg "$U&view=top&labels=1&$F"                      "$OUT/top-labels.png" 1920 1080
bg "$U&view=exploded&$F"                          "$OUT/exploded.png" 1920 1080
waitall
bg "$U&view=internals&$F"                         "$OUT/internals.png" 1920 1080
bg "$U&view=internals&xray=1&dark=1&$F"           "$OUT/xray.png" 1920 1080
bg "$U&view=accent&caps=accent&dark=1&frame=3&$F" "$OUT/accent-keycaps.png" 1920 1080
waitall
bg "$U&view=oled-both&dark=1&$F&frame=6"          "$OUT/oled-closeup.png" 1920 1080
bg "$U&view=oled&dark=1&$F&frame=5"               "$OUT/oled-closeup-left.png" 1920 1080
bg "$U&view=oled-r&dark=1&$F&frame=6"             "$OUT/oled-closeup-right.png" 1920 1080
waitall
# option A, naked sandwich
bg "$U&build=sandwich&view=sandwich&dark=1&frame=4&$F" "$OUT/sandwich.png" 1920 1080
bg "$U&build=sandwich&view=exploded&$F"           "$OUT/sandwich-exploded.png" 1920 1080
bg "$U&view=sandwich&dark=1&frame=4&$F"           "$OUT/revc-dark.png" 1920 1080
waitall
fi
if [ -z "$ONLY" ] || [ "$ONLY" = turntable ]; then
# turntable: 36 frames, 10 degrees apart; OLED steps at 8 fps (2 OLED frames per 3 turntable frames at 12 fps)
i=0
while [ $i -lt 36 ]; do
  for j in 0 1 2 3; do
    k=$((i + j)); [ $k -ge 36 ] && break
    f=$(( (k * 2 / 3) % 24 ))
    bg "$U&view=turn&az=$((k * 10))&frame=$f&w=960&h=540" "$OUT/turntable/frame_$(printf %02d $k).png" 960 540
  done
  waitall
  i=$((i + 4))
done
"$R/.venv/bin/python" -I "$R/tools/make_gif.py" "$OUT/turntable" "$OUT/turntable.gif"
fi
if [ -z "$ONLY" ] || [ "$ONLY" = effects ]; then
# RGB effects GIF, 10 fps: solid, breathe, spectrum, swirl (ZMK effects at speed 3) + reactive (demo only).
# Brightness 20 % (reactive 30 %; breathe always swings up to the 40 % cap, as in ZMK).
rm -f "$OUT/rgb-effects/"*.png
L="$OUT/rgb-effects/labels.txt"; : > "$L"
n=0
frame() { # $1 = url params, $2 = caption
  bg "$U&view=hero-dark&w=960&h=540&frame=$((n % 24))&$1" "$OUT/rgb-effects/frame_$(printf %03d $n).png" 960 540
  echo "$2" >> "$L"; n=$((n + 1)); [ $((n % 4)) -eq 0 ] && waitall; return 0
}
for k in 0 1 2 3 4 5; do frame "bri=20&effect=solid" "Solid (default) · hue 200"; done
for k in $(seq 0 15); do frame "effect=breathe&t=$(echo "$k * 0.25" | bc)" "Breathe · 4 s cycle, up to the 40 % cap"; done
for k in $(seq 0 15); do frame "bri=20&effect=spectrum&t=$(echo "$k * 0.375" | bc)" "Spectrum · whole board cycles hue"; done
for k in $(seq 0 15); do frame "bri=20&effect=swirl&t=$(echo "$k * 0.1875" | bc)" "Swirl · rainbow along the LED chain"; done
for k in $(seq 0 13); do frame "bri=30&effect=reactive&typing=1&t=$(echo "$k * 0.15" | bc)" "Reactive · demo only, not in ZMK v0.3"; done
waitall
"$R/.venv/bin/python" -I "$R/tools/make_effects_gif.py" "$OUT/rgb-effects" "$L" "$OUT/rgb-effects.gif"
fi
ls -la "$OUT"
