#!/bin/sh
# usage: shoot.sh <url> <out.png> <w> <h> [budget_ms]
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for TRY in 1 2 3; do
PROFILE=$(mktemp -d "${TMPDIR:-/tmp}/eclipse-chrome.XXXXXX")
"$CHROME" --headless=new --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --enable-webgl --ignore-gpu-blocklist \
  --hide-scrollbars --no-first-run --no-default-browser-check --user-data-dir="$PROFILE" \
  --window-size="$3,$4" --virtual-time-budget="${5:-$((20000 + (TRY - 1) * 20000))}" --screenshot="$2" "$1" >/dev/null 2>&1
rm -rf "$PROFILE"
SZ=$(wc -c < "$2" 2>/dev/null || echo 0)
PY="$(dirname "$0")/../.venv/bin/python"
BLANK=1; [ -x "$PY" ] && "$PY" -I "$(dirname "$0")/is_blank.py" "$2" && BLANK=0
[ "$SZ" -gt $(($3 * $4 / 8)) ] && [ $BLANK -eq 1 ] && break
echo "retry $TRY: $2 looks blank ($SZ bytes)" >&2
done
