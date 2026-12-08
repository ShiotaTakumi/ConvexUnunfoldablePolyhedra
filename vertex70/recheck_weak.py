"""A second check of the two weak caps, with code of its own: the spanning trees are listed one by
one, and the paths are developed and tested by other functions than those of weak.py.

Nothing of weak.py or weak_cap/ is used. For each weak cap, with the guard (the face of the solid
across its designated edge) as an extra face:
  1. the local dual graph of the 18 triangles is rebuilt from the faces of the solid; all its
     spanning trees are listed (every set of 17 of its 25 edges is tried) and their number is
     compared with the matrix-tree theorem;
  2. every path of weak-certificate.json is developed in ball arithmetic (python-flint arb,
     4096 bits): the next triangle is put on the far side of the shared edge; then a rational point
     is exhibited that lies strictly inside both the first and the last triangle of the path
     (six strict signs in ball arithmetic);
  3. every spanning tree contains all the edges crossed by at least one such path.
"""
from fractions import Fraction as F
from itertools import combinations, pairwise

from flint import arb, ctx, fmpq

BITS = 4096
# (weak cell, strong cell that holds its guard)
GUARDS = ((2, 0), (3, 1))
NODES, EDGES, TREES, PATHS = 18, 25, 63800, 151


def edges(face):
    return {tuple(sorted(e)) for e in pairwise((*face, face[0]))}


def determinant(matrix):
    m = [row[:] for row in matrix]
    d = F(1)
    for c in range(len(m)):
        p = next((i for i in range(c, len(m)) if m[i][c] != 0), None)
        if p is None:
            return F(0)
        if p != c:
            m[c], m[p] = m[p], m[c]
            d = -d
        d *= m[c][c]
        for i in range(c + 1, len(m)):
            if m[i][c] != 0:
                f = m[i][c] / m[c][c]
                m[i] = [x - f * y for x, y in zip(m[i], m[c])]
    return d


def spanning_trees(n, dual):
    trees = []
    for subset in combinations(range(len(dual)), n - 1):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for e in subset:
            a, b = find(dual[e][0]), find(dual[e][1])
            if a == b:
                break
            parent[a] = b
        else:
            trees.append(frozenset(subset))
    return trees


def third(P, a, b, c, pa, pb, opposite=None):
    """Plane position of c from the placed a, b; on the side of ab away from the point `opposite`."""
    u = [P[b][i] - P[a][i] for i in range(3)]
    v = [P[c][i] - P[a][i] for i in range(3)]
    uu = sum(x * x for x in u)
    t = sum(x * y for x, y in zip(u, v)) / uu
    w = (u[1]*v[2] - u[2]*v[1], u[2]*v[0] - u[0]*v[2], u[0]*v[1] - u[1]*v[0])
    h = sum(x * x for x in w).sqrt() / uu
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    foot = (pa[0] + t * dx, pa[1] + t * dy)
    left, right = (foot[0] - h * dy, foot[1] + h * dx), (foot[0] + h * dy, foot[1] - h * dx)
    if opposite is None:
        return left
    side = dx * (opposite[1] - pa[1]) - dy * (opposite[0] - pa[0])
    assert side > 0 or side < 0
    return right if side > 0 else left


def unfold(P, faces, path):
    a, b, c = faces[path[0]]
    length = sum((P[b][i] - P[a][i]) ** 2 for i in range(3)).sqrt()
    first = {a: (arb(0), arb(0)), b: (length, arb(0))}
    first[c] = third(P, a, b, c, first[a], first[b])
    current = first
    for f, g in pairwise(path):
        shared = [v for v in faces[g] if v in faces[f]]
        assert len(shared) == 2
        a, b = shared
        c, = [v for v in faces[g] if v not in shared]
        o, = [v for v in faces[f] if v not in shared]
        current = {a: current[a], b: current[b], c: third(P, a, b, c, current[a], current[b], current[o])}
    return first, current


def midpoint(x):
    man, exp = x.mid().man_exp()
    return F(int(man)) * F(2) ** int(exp)


def clip(polygon, a, b):
    """The part of a convex polygon on the left of the line a -> b (exact rationals)."""
    side = lambda p: (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])
    out = []
    for p, q in zip(polygon, polygon[1:] + polygon[:1]):
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
            t = sp / (sp - sq)
            out.append((p[0] + t*(q[0]-p[0]), p[1] + t*(q[1]-p[1])))
    return out


def counterclockwise(tri):
    a, b, c = tri
    return tri if (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]) > 0 else [a, c, b]


def strictly_inside(point, tri):
    x, y = (arb(fmpq(c.numerator, c.denominator)) for c in point)
    signs = set()
    for (ax, ay), (bx, by) in zip(tri, tri[1:] + tri[:1]):
        s = (bx - ax) * (y - ay) - (by - ay) * (x - ax)
        if not (s > 0 or s < 0):
            return False
        signs.add(bool(s > 0))
    return len(signs) == 1


def overlap(first, last):
    """True when a rational point is certainly strictly inside both triangles (vertex positions are arb balls)."""
    t1, t2 = list(first.values()), list(last.values())
    polygon = counterclockwise([(midpoint(x), midpoint(y)) for x, y in t1])
    q2 = counterclockwise([(midpoint(x), midpoint(y)) for x, y in t2])
    for a, b in zip(q2, q2[1:] + q2[:1]):
        polygon = clip(polygon, a, b)
        if len(polygon) < 3:
            return False
    centre = (sum(p[0] for p in polygon) / len(polygon), sum(p[1] for p in polygon) / len(polygon))
    return strictly_inside(centre, t1) and strictly_inside(centre, t2)


def check(solid, certificate):
    ctx.prec = BITS
    P = [tuple(arb(fmpq(F(c).numerator, F(c).denominator)) for c in p) for p in solid['points']]
    facets = solid['facets']
    lines = []
    for (cell, neighbor), saved in zip(GUARDS, certificate['cells'], strict=True):
        ids = solid['cell_vertices'][cell]
        seam = tuple(sorted(ids[:2]))
        guard, = [f for f in solid['cell_faces'][neighbor] if seam in edges(facets[f])]
        faces = [tuple(facets[f]) for f in [*solid['cell_faces'][cell], guard]]
        n = len(faces)
        assert all(len(f) == 3 for f in faces)
        dual = sorted((i, j) for i in range(n) for j in range(i + 1, n) if len(set(faces[i]) & set(faces[j])) == 2)
        assert [e for e in dual if n - 1 in e] == [e for e in dual if n - 1 in e and set(faces[e[0]]) & set(faces[n - 1]) == set(seam)]
        assert sum(1 for e in dual if n - 1 in e) == 1
        laplacian = [[F(0)] * n for _ in range(n)]
        for a, b in dual:
            laplacian[a][a] += 1
            laplacian[b][b] += 1
            laplacian[a][b] -= 1
            laplacian[b][a] -= 1
        count = determinant([row[1:] for row in laplacian[1:]])
        trees = spanning_trees(n, dual)
        assert count == len(trees) == saved['trees'] == TREES and n == NODES and len(dual) == EDGES
        assert len(saved['proof_paths']) == PATHS
        index = {e: i for i, e in enumerate(dual)}
        hinge_sets = []
        for path in saved['proof_paths']:
            assert len(set(path)) == len(path) >= 2 and all(0 <= f < n for f in path)
            first, last = unfold(P, faces, path)
            assert overlap(first, last), path
            hinge_sets.append(frozenset(index[tuple(sorted(e))] for e in pairwise(path)))
        uncovered = sum(1 for t in trees if not any(h <= t for h in hinge_sets))
        assert uncovered == 0
        lines.append(f'weak cell {cell}, second check: {len(trees)} dual spanning trees listed one by one '
                     f'(matrix-tree {int(count)}), {len(hinge_sets)} paths with a common interior point ({BITS} bits), '
                     f'0 trees uncovered.')
    return lines


if __name__ == '__main__':
    import gzip
    import json
    from pathlib import Path
    import sys
    if not __debug__:
        sys.exit('Run without -O.')
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(1_000_000)
    here = Path(__file__).resolve().parent
    solid = json.loads(gzip.decompress((here / 'solid.json.gz').read_bytes()))
    for line in check(solid, json.loads((here / 'weak-certificate.json').read_bytes())):
        print(line, flush=True)
