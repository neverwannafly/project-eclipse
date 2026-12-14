#!/bin/sh
# Laptop-side checks for the firmware folder. Run from anywhere:
#   sh firmware/tests/run_tests.sh
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python
echo "== 1. generated C headers are up to date with the PNG frames"
$PY animations/png2c.py --check
echo "== 2. keymap binding counts"
python3 zmk-config/scripts/check_keymap.py
echo "== 3. compile compositor + frames on the host (warnings are errors)"
OUT=$(mktemp -d)
cc -std=c11 -Wall -Wextra -Werror -pedantic -O2 -Itests/stub -Izmk-config/src \
   tests/compose_test.c zmk-config/src/eclipse_compose.c \
   zmk-config/src/art/rocket_frames.c zmk-config/src/art/planet_frames.c -o "$OUT/compose_test"
echo "== 4. C compositor output == Python preview"
"$OUT/compose_test" | $PY tests/compare_compose.py
rm -rf "$OUT"
echo "== 5. Arduino sketches: C++ syntax/type check against stub headers (not avr-gcc)"
for f in arduino/*/*.ino; do
  c++ -std=gnu++11 -Wall -Wextra -Werror -fsyntax-only -Itests/arduino_stub -include Arduino.h -x c++ "$f"
  echo "   ok $f"
done
echo "ALL TESTS PASSED"
