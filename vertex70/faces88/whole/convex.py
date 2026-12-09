"""Independent exact check that a polygonal solid is a convex polyhedron with exactly the given faces.

Written without using the checkers of tools/below101 (poly70.py, whole.py).  Input: a JSON (optionally gzip)
with 'points' (rational strings) and 'polygons' (vertex cycles).  All arithmetic is exact (integers after
clearing denominators coordinate-wise is not needed; Fraction is used throughout).

Checks, with H = conv(points):
  (1) the points are pairwise distinct;
  (2) every polygon has >= 3 distinct vertices, all on one plane, and every other point lies strictly on one
      side of that plane (so the plane supports H and meets the point set exactly in the polygon's vertices);
  (3) every polygon is strictly convex in its plane: for each side, every other vertex of the polygon is
      strictly to its left (w.r.t. the outward normal), so the cycle is a simple convex polygon, no three
      vertices collinear, oriented counterclockwise seen from outside;
  (4) every undirected side lies in exactly two polygons, traversed in opposite directions;
  (5) the link of every vertex is one cycle, the dual graph is connected, and V - E + F = 2;
  (6) every point is a vertex of some polygon.
Then the polygons are the facets of H, the points are its vertices and the sides are its edges (see the note).
Optionally (7): the triangles in 'faces' refine the polygons and the flat edges are exactly the triangle edges
that are not polygon sides.
"""
import gzip, json, sys
from fractions import Fraction as F


def load(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as f:
        return json.load(f)


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def sign(x): return (x > 0) - (x < 0)


def check(s):
    P = [tuple(F(x) for x in p) for p in s['points']]
    Q = [list(f) for f in s['polygons']]
    n = len(P)
    log = []
    assert len(set(P)) == n, '(1) repeated point'
    strict = 0
    normals = []
    for i, f in enumerate(Q):
        assert len(f) >= 3 and len(set(f)) == len(f), ('(2) bad polygon', i)
        a = P[f[0]]
        # a normal from the first vertex and any two others that are not collinear with it
        nrm = None
        for j in range(1, len(f)):
            for k in range(j + 1, len(f)):
                c = cross(sub(P[f[j]], a), sub(P[f[k]], a))
                if c != (0, 0, 0):
                    nrm = c; break
            if nrm: break
        assert nrm, ('(2) collinear polygon', i)
        assert all(dot(nrm, sub(P[v], a)) == 0 for v in f), ('(2) not planar', i)
        side = {sign(dot(nrm, sub(P[v], a))) for v in range(n) if v not in f}
        assert 0 not in side and len(side) == 1, ('(2) not a supporting plane, or another point on it', i, side)
        if side == {1}:
            nrm = tuple(-x for x in nrm)       # outward: every other point strictly below
        strict += n - len(f)
        # (3) strictly convex, counterclockwise seen from outside
        m = len(f)
        for k in range(m):
            u, v = P[f[k]], P[f[(k + 1) % m]]
            for w in f:
                if w in (f[k], f[(k + 1) % m]):
                    continue
                assert dot(cross(sub(v, u), sub(P[w], u)), nrm) > 0, ('(3) not strictly convex / not ccw', i)
        normals.append(nrm)
    log.append('(2) %d polygons on supporting planes, %d strict signs' % (len(Q), strict))
    log.append('(3) every polygon strictly convex and counterclockwise seen from outside')
    # (4)
    half = {}
    for i, f in enumerate(Q):
        for k in range(len(f)):
            e = (f[k], f[(k + 1) % len(f)])
            assert e not in half, ('(4) directed side twice', e)
            half[e] = i
    assert all((v, u) in half for (u, v) in half), '(4) a side in only one polygon'
    E = len(half) // 2
    log.append('(4) %d sides, each in exactly two polygons with opposite directions' % E)
    # (5) vertex links are single cycles: around v, polygon containing (v,w) -> next side (v, w') where the
    # polygon has (u, v) ... ; walk: from half-edge (v,w) in polygon i, the previous side of i ends at v: (x, v);
    # its twin (v, x) is the next half-edge around v.
    prev = {}
    for i, f in enumerate(Q):
        for k in range(len(f)):
            prev[(f[k], f[(k + 1) % len(f)])] = (f[k - 1], f[k])
    out = {}
    for (u, v) in half:
        out.setdefault(u, []).append(v)
    assert set(out) == set(range(n)), '(6) a point is on no polygon'
    for v, ws in out.items():
        start = (v, ws[0]); e = start; seen = 0
        while True:
            x, _ = prev[e]
            e = (v, x); seen += 1
            if e == start: break
            assert seen <= len(ws)
        assert seen == len(ws), ('(5) vertex link is not one cycle', v)
    adj = {i: set() for i in range(len(Q))}
    for (u, v), i in half.items():
        adj[i].add(half[(v, u)])
    seen = {0}; st = [0]
    while st:
        for j in adj[st.pop()]:
            if j not in seen: seen.add(j); st.append(j)
    assert len(seen) == len(Q), '(5) dual graph not connected'
    assert n - E + len(Q) == 2, '(5) Euler characteristic'
    log.append('(5) every vertex link one cycle, dual graph connected, V - E + F = %d - %d + %d = 2' % (n, E, len(Q)))
    log.append('(6) every point is a vertex of a polygon')
    # (7) optional: triangles refine the polygons
    if 'faces' in s:
        sides = {tuple(sorted(e)) for e in half}
        tri_edges = set()
        count = [0] * len(Q)
        for t in s['faces']:
            hit = [i for i, f in enumerate(Q) if set(t) <= set(f)]
            assert len(hit) == 1, ('(7) triangle not in exactly one polygon', t)
            count[hit[0]] += 1
            for k in range(3):
                tri_edges.add(tuple(sorted((t[k], t[(k + 1) % 3]))))
        assert all(count[i] == len(f) - 2 for i, f in enumerate(Q)), '(7) a polygon is not split into len-2 triangles'
        flat = {tuple(sorted(e)) for e in s.get('flat_edges', [])}
        assert sides <= tri_edges and tri_edges - sides == flat, '(7) flat edges'
        log.append('(7) %d triangles refine the polygons (each polygon into len-2 triangles); the %d flat edges are '
                   'exactly the triangle edges that are not sides' % (len(s['faces']), len(flat)))
    sizes = {}
    for f in Q: sizes[len(f)] = sizes.get(len(f), 0) + 1
    log.insert(0, '%d points, %d polygons %s' % (n, len(Q), dict(sorted(sizes.items()))))
    return log


if __name__ == '__main__':
    for line in check(load(sys.argv[1])):
        print(line)
    print('convex polyhedron: OK')
