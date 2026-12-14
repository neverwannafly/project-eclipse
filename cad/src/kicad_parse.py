"""Minimal KiCad 6 .kicad_pcb s-expression parser (no dependencies)."""
import re, math, json, sys

TOK = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')

def parse_sexpr(text):
    stack = [[]]
    pos = 0
    n = len(text)
    while pos < n:
        m = TOK.match(text, pos)
        if not m:
            break
        pos = m.end()
        if m.group(1):
            stack.append([])
        elif m.group(2):
            top = stack.pop()
            stack[-1].append(top)
        elif m.group(3) is not None:
            stack[-1].append(m.group(3))
        elif m.group(4) is not None:
            stack[-1].append(m.group(4))
    return stack[0][0]

def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]

def first(node, key):
    r = find(node, key)
    return r[0] if r else None

def load(path):
    with open(path) as f:
        root = parse_sexpr(f.read())
    fps = []
    for fp in find(root, 'footprint'):
        at = first(fp, 'at')
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 and at[3] not in ('locked','unlocked') else 0.0
        layer = first(fp, 'layer')[1]
        ref = None; val = None
        for t in find(fp, 'fp_text'):
            if t[1] == 'reference': ref = t[2]
            if t[1] == 'value': val = t[2]
        pads = []
        for p in find(fp, 'pad'):
            pat = first(p, 'at'); size = first(p, 'size'); drill = first(p, 'drill')
            pads.append({'num': p[1], 'type': p[2], 'shape': p[3],
                         'at': [float(pat[1]), float(pat[2])],
                         'size': [float(size[1]), float(size[2])] if size else None,
                         'drill': [v for v in drill[1:] if not isinstance(v, list)] if drill else None})
        # graphic lines in footprint (fab/courtyard) for bounding
        gfx = []
        for kind in ('fp_line', 'fp_rect'):
            for g in find(fp, kind):
                s = first(g, 'start'); e = first(g, 'end'); ly = first(g, 'layer')[1]
                gfx.append({'kind': kind, 'layer': ly, 's': [float(s[1]), float(s[2])], 'e': [float(e[1]), float(e[2])]})
        fps.append({'lib': fp[1], 'layer': layer, 'x': x, 'y': y, 'rot': rot, 'ref': ref, 'value': val, 'pads': pads, 'gfx': gfx})
    edges = []
    for kind in ('gr_line', 'gr_arc'):
        for g in find(root, kind):
            ly = first(g, 'layer')
            if not ly or ly[1] != 'Edge.Cuts':
                continue
            s = first(g, 'start'); e = first(g, 'end')
            item = {'kind': kind, 's': (float(s[1]), float(s[2])), 'e': (float(e[1]), float(e[2]))}
            if kind == 'gr_arc':
                mid = first(g, 'mid'); ang = first(g, 'angle')
                if mid: item['mid'] = (float(mid[1]), float(mid[2]))
                if ang: item['angle'] = float(ang[1])
            edges.append(item)
    for g in find(root, 'gr_circle'):
        ly = first(g, 'layer')
        if ly and ly[1] == 'Edge.Cuts':
            c = first(g, 'center'); e = first(g, 'end')
            edges.append({'kind': 'gr_circle', 's': (float(c[1]), float(c[2])), 'e': (float(e[1]), float(e[2]))})
    return fps, edges

if __name__ == '__main__':
    fps, edges = load(sys.argv[1])
    from collections import Counter
    print(Counter(e['kind'] for e in edges))
    for f in fps:
        if 'Breakaway' in f['lib'] or 'SK6812' in f['lib'] or 'D3_SMD' in f['lib'] or 'WS2812' in f['lib']:
            continue
        print(f"{f['lib']:28s} {str(f['ref']):8s} {f['layer']:5s} {f['x']:9.3f} {f['y']:9.3f} {f['rot']:7.1f}")
