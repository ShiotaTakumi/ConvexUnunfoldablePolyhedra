"""Build the 100-vertex solid with 120 faces from the 100-vertex solid of the parent directory.

The plan of every cap is kept. Each edge listed in flat.json gets a vertex of its own, its pivot,
in the same cap; the pivots move along the normal of the base triangle of their cap, by the amounts
that make the two triangles on every listed edge coplanar. Since all displacements in a cap are
parallel, the coplanarity conditions are linear in them: one square linear system per cap, solved
in exact rationals. Caps 1 and 3 are the half-turn images of caps 0 and 2 and get the same edges
and pivots (flat.json lists them in the local numbering of a cap).

Run without arguments, this rebuilds the solid and compares it with solid.json.gz.
"""
from collections import defaultdict
import copy
from fractions import Fraction
import gzip
from itertools import pairwise
import json
from pathlib import Path
import sys

from flint import fmpq

sys.set_int_max_str_digits(1_000_000)   # the coordinates are long rationals
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
TWIN = {0: 1, 2: 3}
KINDS = (('strong', 0), ('weak', 2))


def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def det(p, q, r, s): return dot(cross(sub(q, p), sub(r, p)), sub(s, p))


def rational(text):
    x = Fraction(text)
    return fmpq(x.numerator, x.denominator)


def read_json(path):
    raw = Path(path).read_bytes()
    return json.loads(gzip.decompress(raw) if str(path).endswith('.gz') else raw)


def serialize(solid):
    """The bytes stored (gzipped) in solid.json.gz."""
    return (json.dumps(solid) + '\n').encode()


class Base:
    """The 100-vertex solid of the parent directory: its points, its triangles and, for every cap,
    its interior edges and the three edges of its rim."""

    def __init__(self):
        self.solid = read_json(PARENT / 'solid.json.gz')
        self.points = [tuple(rational(c) for c in p) for p in self.solid['points']]
        self.facets = [tuple(f) for f in self.solid['facets']]
        self.ids = self.solid['cell_vertices']
        self.cell_faces = self.solid['cell_faces']
        self.normal, self.inner, self.seams = [], [], []
        for cell in range(4):
            a, b, c = (self.points[v] for v in self.ids[cell][:3])
            self.normal.append(cross(sub(b, a), sub(c, a)))
            incident = defaultdict(list)
            for f in self.cell_faces[cell]:
                for e in pairwise((*self.facets[f], self.facets[f][0])):
                    incident[tuple(sorted(e))].append(f)
            inner, seams = {}, []
            for e, fs in sorted(incident.items()):
                if len(fs) == 2:
                    f, g = fs
                    c, = set(self.facets[f]) - set(e)
                    d, = set(self.facets[g]) - set(e)
                    inner[e] = (f, g, c, d)
                else:       # a rim edge: the apex of the triangle of the neighbouring cap across it
                    other, = [h for h, face in enumerate(self.facets) if h != fs[0] and set(e) <= set(face)]
                    d, = set(self.facets[other]) - set(e)
                    seams.append((fs[0], d))
            assert len(seams) == 3
            self.inner.append(inner)
            self.seams.append(seams)

    def glob(self, cell, picks):
        """Picks [[a, b], pivot] in the local numbering of a cap -> (edge, pivot) in that of the solid."""
        ids = self.ids[cell]
        return [(tuple(sorted((ids[a], ids[b]))), ids[p]) for (a, b), p in picks]

    def flatten(self, points, cell, picks):
        """Move the pivots of the cap along its normal so that the picked edges are flat.
        Returns None if the linear system is singular."""
        picks = self.glob(cell, picks)
        if not picks:
            return points
        n = self.normal[cell]
        pivots = [p for _, p in picks]
        assert len(set(pivots)) == len(pivots) and all(p in self.ids[cell][3:] for p in pivots)
        k = len(picks)
        rows = []
        for e, _ in picks:
            f, g, c, d = self.inner[cell][e]
            quad = (e[0], c, e[1], d)
            base = det(*(points[v] for v in quad))
            row = [fmpq(0)] * k
            for j, p in enumerate(pivots):
                if p in quad:   # the determinant is linear in the displacements (all parallel to n)
                    row[j] = det(*(tuple(x + y for x, y in zip(points[v], n)) if v == p else points[v]
                                   for v in quad)) - base
            rows.append(row + [-base])
        for c in range(k):
            p = next((i for i in range(c, k) if rows[i][c] != 0), None)
            if p is None:
                return None
            rows[c], rows[p] = rows[p], rows[c]
            for i in range(k):
                if i != c and rows[i][c] != 0:
                    f = rows[i][c] / rows[c][c]
                    rows[i] = [x - f * y for x, y in zip(rows[i], rows[c])]
        new = list(points)
        for j, p in enumerate(pivots):
            t = rows[j][k] / rows[j][j]
            new[p] = tuple(x + t * y for x, y in zip(points[p], n))
        return new

    def pairs(self, cell, picks):
        return [self.inner[cell][e][:2] for e, _ in self.glob(cell, picks)]

    def locally_convex(self, new, cell, picks):
        """Every interior edge of the cap and its three rim edges bend the same way as before;
        the bend is zero exactly at the picked edges."""
        flat = {e for e, _ in self.glob(cell, picks)}
        for e, (f, g, c, d) in self.inner[cell].items():
            x = det(*(new[v] for v in self.facets[f]), new[d])
            if e in flat:
                if x != 0:
                    return False
            elif x == 0 or (x > 0) != (det(*(self.points[v] for v in self.facets[f]), self.points[d]) > 0):
                return False
        for f, d in self.seams[cell]:
            x = det(*(new[v] for v in self.facets[f]), new[d])
            if x == 0 or (x > 0) != (det(*(self.points[v] for v in self.facets[f]), self.points[d]) > 0):
                return False
        return True

    def polygons(self, new, pairs):
        """The faces after merging the coplanar pairs of triangles, as vertex cycles with the
        orientation of the triangles. None unless every merged face is a strictly convex polygon
        whose vertices are exactly the vertices of its triangles."""
        parent = list(range(len(self.facets)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for a, b in pairs:
            parent[find(a)] = find(b)
        groups = defaultdict(list)
        for f in range(len(self.facets)):
            groups[find(f)].append(f)
        out = []
        for group in groups.values():
            directed = set()
            for f in group:
                for e in pairwise((*self.facets[f], self.facets[f][0])):
                    if (e[1], e[0]) in directed:
                        directed.remove((e[1], e[0]))
                    else:
                        directed.add(e)
            follow = dict(directed)
            if len(follow) != len(directed) or len(follow) != len(group) + 2:
                return None
            cycle = [min(follow)]
            while follow[cycle[-1]] != cycle[0] and len(cycle) <= len(follow):
                cycle.append(follow[cycle[-1]])
            if len(cycle) != len(follow) or set(cycle) != set().union(*(self.facets[f] for f in group)):
                return None
            a, b, c = (new[v] for v in self.facets[group[0]])
            n = cross(sub(b, a), sub(c, a))
            k = len(cycle)
            for i in range(k):
                p, q, r = new[cycle[i]], new[cycle[(i + 1) % k]], new[cycle[(i + 2) % k]]
                if not dot(cross(sub(q, p), sub(r, q)), n) > 0:
                    return None
            out.append(cycle)
        return sorted(out)

    def build(self, flat):
        """flat: {'strong': picks of cap 0, 'weak': picks of cap 2}. The solid, or None if the
        system is singular, the solid is not convex, or a merged face is not a strict polygon.
        The solid keeps the 196 triangles as 'facets'; its faces are 'polygons'."""
        new, pairs = list(self.points), []
        for kind, cell in KINDS:
            for c in (cell, TWIN[cell]):
                new = self.flatten(new, c, flat[kind])
                if new is None:
                    return None
                pairs += self.pairs(c, flat[kind])
        for kind, cell in KINDS:
            for c in (cell, TWIN[cell]):
                if not self.locally_convex(new, c, flat[kind]):
                    return None
        polygons = self.polygons(new, pairs)
        if polygons is None:
            return None
        solid = copy.deepcopy(self.solid)
        solid['points'] = [[str(Fraction(int(c.p), int(c.q))) for c in p] for p in new]
        solid['polygons'] = polygons
        solid['flat_edges'] = sorted(list(e) for kind, cell in KINDS for c in (cell, TWIN[cell])
                                     for e, _ in self.glob(c, flat[kind]))
        return solid


def construct():
    return Base().build(read_json(HERE / 'flat.json'))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    solid = construct()
    assert solid is not None
    assert serialize(solid) == gzip.decompress((HERE / 'solid.json.gz').read_bytes())
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(serialize(solid))
    print(f"All coordinates and faces agree: 100 vertices, {len(solid['flat_edges'])} flat edges, "
          f"{len(solid['polygons'])} faces.")
