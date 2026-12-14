#!/usr/bin/env python3
"""Count bindings per layer in a ZMK .keymap file and catch common typos.

Usage:
    python3 scripts/check_keymap.py                       # checks config/*.keymap
    python3 scripts/check_keymap.py config/corne.keymap --expect 42
    python3 scripts/check_keymap.py --keys-h path/to/zmk/app/include/dt-bindings/zmk/keys.h

What it checks (no ZMK install needed, plain Python 3):
  * every layer inside `keymap { ... }` has exactly N bindings
    (N = 42 for corne.keymap, 6 for eclipse_bb.keymap, or --expect)
  * every binding starts with a known behavior (&kp, &mo, &bt, ...)
  * each behavior has the right number of parameters
  * optionally: every &kp key name exists in ZMK's keys.h (--keys-h, or
    auto-detected at ../vendor/zmk-v0.3 next to this repo)
Exit code 0 = all good, 1 = problems found.
"""
import argparse
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

EXPECT = {"corne.keymap": 42, "eclipse_bb.keymap": 6}

# behavior -> number of parameters it takes in a keymap
PARAMS = {
    "&kp": 1, "&mo": 1, "&to": 1, "&tog": 1, "&sl": 1, "&sk": 1, "&lt": 2, "&mt": 2,
    "&trans": 0, "&none": 0, "&bootloader": 0, "&sys_reset": 0, "&studio_unlock": 0,
    "&caps_word": 0, "&key_repeat": 0, "&gresc": 0, "&soft_off": 0,
    "&out": 1, "&ext_power": 1, "&kt": 1, "&rgb_ug": 1,
}
# &bt commands: how many extra numbers follow the command name
BT_ARGS = {"BT_SEL": 1, "BT_DISC": 1, "BT_CLR": 0, "BT_CLR_ALL": 0, "BT_NXT": 0, "BT_PRV": 0}
OUT_ARGS = {"OUT_TOG", "OUT_USB", "OUT_BLE"}
# &rgb_ug commands (dt-bindings/zmk/rgb.h); RGB_COLOR_HSB(h,s,b) is one token
RGB_ARGS = {"RGB_TOG", "RGB_ON", "RGB_OFF", "RGB_HUI", "RGB_HUD", "RGB_SAI", "RGB_SAD",
            "RGB_BRI", "RGB_BRD", "RGB_SPI", "RGB_SPD", "RGB_EFF", "RGB_EFR"}
EP_ARGS = {"EP_ON", "EP_OFF", "EP_TOG"}


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    return re.sub(r"//[^\n]*", " ", text)


def find_block(text, start):
    """Given index of an opening '{', return index just after its matching '}'."""
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i + 1
    raise ValueError("unbalanced braces")


def layers(text):
    m = re.search(r"\bkeymap\s*\{", text)
    if not m:
        raise ValueError("no `keymap {` node found")
    body = text[m.end() - 1:find_block(text, m.end() - 1)]
    out = []
    for lm in re.finditer(r"(\w+)\s*\{", body[1:]):
        name = lm.group(1)
        s = lm.end()  # index in body[1:]
        block = body[1:][lm.end() - 1:find_block(body[1:], lm.end() - 1)]
        bm = re.search(r"\bbindings\s*=\s*<(.*?)>\s*;", block, flags=re.S)
        if bm:
            dn = re.search(r'display-name\s*=\s*"([^"]*)"', block)
            out.append((name, dn.group(1) if dn else "", bm.group(1)))
    # finditer also matches nested nodes; keep unique names in order
    seen, uniq = set(), []
    for item in out:
        if item[0] not in seen:
            seen.add(item[0])
            uniq.append(item)
    return uniq


def tokenize(bindings):
    # keep function-like macros such as LG(LS(N4)) as one token
    tokens, depth, cur = [], 0, ""
    for ch in bindings:
        if ch in "()":
            depth += 1 if ch == "(" else -1
            cur += ch
        elif ch.isspace() and depth == 0:
            if cur:
                tokens.append(cur)
                cur = ""
        else:
            cur += ch
    if cur:
        tokens.append(cur)
    return tokens


def parse_bindings(tokens, defines):
    """Group tokens into bindings; return (list_of_bindings, problems)."""
    out, problems, i = [], [], 0
    while i < len(tokens):
        t = tokens[i]
        if not t.startswith("&"):
            problems.append(f"unexpected token '{t}' (missing '&' or extra parameter?)")
            i += 1
            continue
        if t == "&bt":
            cmd = tokens[i + 1] if i + 1 < len(tokens) else ""
            n = BT_ARGS.get(cmd)
            if n is None:
                problems.append(f"unknown &bt command '{cmd}'")
                n = 0
            out.append(tokens[i:i + 2 + n])
            i += 2 + n
            continue
        if t not in PARAMS:
            problems.append(f"unknown behavior '{t}' (add it to PARAMS if it is real)")
            out.append([t])
            i += 1
            continue
        n = PARAMS[t]
        args = tokens[i + 1:i + 1 + n]
        if any(a.startswith("&") for a in args) or len(args) < n:
            problems.append(f"'{t}' needs {n} parameter(s), got {args}")
        if t == "&out" and args and args[0] not in OUT_ARGS:
            problems.append(f"unknown &out command '{args[0]}'")
        if t == "&rgb_ug" and args and args[0] not in RGB_ARGS and not args[0].startswith("RGB_COLOR_HSB("):
            problems.append(f"unknown &rgb_ug command '{args[0]}'")
        if t == "&ext_power" and args and args[0] not in EP_ARGS:
            problems.append(f"unknown &ext_power command '{args[0]}'")
        out.append(tokens[i:i + 1 + n])
        i += 1 + n
    return out, problems


KEY_RE = re.compile(r"^(?:[LR][CSAG]\()*([A-Z0-9_]+)\)*$")


def check_file(path, expect, keys):
    raw = open(path).read()
    text = strip_comments(raw)
    defines = dict(re.findall(r"#define\s+(\w+)\s+(\S+)", text))
    ok = True
    lays = layers(text)
    if not lays:
        print(f"{path}: no layers found")
        return False
    print(f"{os.path.relpath(path)}  (expecting {expect} bindings per layer)")
    for idx, (name, dn, body) in enumerate(lays):
        bindings, problems = parse_bindings(tokenize(body), defines)
        for b in bindings:
            if b[0] == "&kp" and len(b) == 2 and keys is not None:
                m = KEY_RE.match(b[1])
                if not m or m.group(1) not in keys:
                    problems.append(f"&kp {b[1]}: key name not in keys.h")
            if b[0] == "&mo" and len(b) == 2:
                v = defines.get(b[1], b[1])
                if not v.isdigit() or int(v) >= len(lays):
                    problems.append(f"&mo {b[1]}: layer does not exist")
        status = "OK " if len(bindings) == expect and not problems else "BAD"
        print(f"  [{status}] layer {idx} {name:<14} {dn!r:<9} {len(bindings):>3} bindings")
        for p in problems:
            print(f"        - {p}")
        ok &= status == "OK "
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--expect", type=int)
    ap.add_argument("--keys-h")
    args = ap.parse_args()
    files = args.files or sorted(glob.glob(os.path.join(REPO, "config", "*.keymap")))
    keys_h = args.keys_h
    if not keys_h:
        cand = os.path.join(REPO, "..", "vendor", "zmk-v0.3", "app", "include", "dt-bindings",
                            "zmk", "keys.h")
        keys_h = cand if os.path.exists(cand) else None
    keys = None
    if keys_h:
        keys = set(re.findall(r"#define\s+([A-Z0-9_]+)\s", open(keys_h).read()))
        print(f"key names checked against {os.path.relpath(keys_h)}")
    all_ok = True
    for f in files:
        exp = args.expect or EXPECT.get(os.path.basename(f))
        if exp is None:
            print(f"{f}: don't know how many keys to expect; pass --expect N")
            all_ok = False
            continue
        all_ok &= check_file(f, exp, keys)
    print("ALL GOOD" if all_ok else "PROBLEMS FOUND")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
