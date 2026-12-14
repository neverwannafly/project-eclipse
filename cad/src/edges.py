import sys, math
sys.path.insert(0, __import__('os').path.dirname(__file__))
from kicad_parse import load

def chain(edges, tol=0.02):
    segs = [(e['s'], e['e']) for e in edges if e['kind'] == 'gr_line' and math.dist(e['s'], e['e']) > 1e-6]
    loops = []
    used = [False]*len(segs)
    for i in range(len(segs)):
        if used[i]: continue
        used[i] = True
        loop = [segs[i][0], segs[i][1]]
        changed = True
        while changed:
            changed = False
            end = loop[-1]
            for j in range(len(segs)):
                if used[j]: continue
                a, b = segs[j]
                if math.dist(a, end) < tol:
                    loop.append(b); used[j] = True; changed = True; break
                if math.dist(b, end) < tol:
                    loop.append(a); used[j] = True; changed = True; break
            if math.dist(loop[0], loop[-1]) < tol and len(loop) > 3:
                break
        loops.append(loop)
    return loops

if __name__ == '__main__':
    fps, edges = load(sys.argv[1])
    loops = chain(edges)
    for L in loops:
        xs = [p[0] for p in L]; ys = [p[1] for p in L]
        closed = math.dist(L[0], L[-1]) < 0.02
        print(len(L), closed, round(min(xs),2), round(max(xs),2), round(min(ys),2), round(max(ys),2))
