#!/bin/sh
# Re-make every static render in render/out/ by driving the demo in headless Chrome.
# Starts its own python3 http.server on 127.0.0.1:$PORT and stops it again at the end.
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"
PORT=${PORT:-8653}
OUT="$R/out"; mkdir -p "$OUT/turntable"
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
bg "$U&view=hero&w=1920&h=1080"                  "$OUT/hero.png" 1920 1080
bg "$U&view=hero-dark&w=1920&h=1080&frame=6"     "$OUT/hero-dark.png" 1920 1080
bg "$U&view=top&w=1920&h=1080"                   "$OUT/top.png" 1920 1080
waitall
bg "$U&view=top&labels=1&w=1920&h=1080"          "$OUT/top-labels.png" 1920 1080
bg "$U&view=exploded&w=1920&h=1080"              "$OUT/exploded.png" 1920 1080
bg "$U&view=internals&w=1920&h=1080"             "$OUT/internals.png" 1920 1080
waitall
bg "$U&view=oled-both&dark=1&w=1920&h=1080&frame=6" "$OUT/oled-closeup.png" 1920 1080
bg "$U&view=oled&dark=1&w=1920&h=1080&frame=5"   "$OUT/oled-closeup-left.png" 1920 1080
bg "$U&view=oled-r&dark=1&w=1920&h=1080&frame=6" "$OUT/oled-closeup-right.png" 1920 1080
waitall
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
ls -la "$OUT"
