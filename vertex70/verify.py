"""Check the rational 70-vertex hull and its strong and guarded cap certificates."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, pairwise
from math import lcm
import json
from pathlib import Path
import subprocess
import sys

from construct import HERE, RIMS, construct, serialize
import recheck_weak
import weak

SOLID = HERE / 'solid.json.gz'
# (weak cell, strong cell whose first face is its guard)
GUARDS = ((2, 0), (3, 1))
assert GUARDS == recheck_weak.GUARDS


def pair(u, v):
    return min(u, v), max(u, v)


def sides(face):
    return zip(face, face[1:] + face[:1])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def cross(a, b):
    return tuple(a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3))


def supports(points, facets):
    """Check in integers that the facets bound the convex hull of the points, every point is a
    vertex, and every edge is a true ridge; return the ridges and the number of strict signs."""
    homogeneous = []
    for p in points:
        denominator = lcm(*(x.denominator for x in p))
        homogeneous.append((tuple(x.numerator * (denominator // x.denominator) for x in p), denominator))

    def delta(a, b):
        v, d = homogeneous[a]
        w, e = homogeneous[b]
        return tuple(x * e - y * d for x, y in zip(v, w, strict=True))

    incident = defaultdict(list)
    at_vertex = defaultdict(list)
    strict = 0
    for face in facets:
        assert len(face) == len(set(face)) >= 3
        u, v, w = face[:3]
        plane = cross(delta(v, u), delta(w, u))
        assert any(plane)
        vertices = set(face)
        for j in range(len(points)):
            d = dot(plane, delta(j, u))
            if j in vertices:
                assert d == 0
                at_vertex[j].append(plane)
            else:
                assert d < 0
                strict += 1
        for a, b in sides(face):
            ab = delta(b, a)
            assert all(dot(plane, cross(ab, delta(v, a))) > 0
                       for v in vertices - {a, b})
            incident[pair(a, b)].append((a, b))
    assert set(at_vertex) == set(range(len(points)))
    assert all(any(dot(a, cross(b, c)) for a, b, c in combinations(normals, 3))
               for normals in at_vertex.values())
    assert all(len(q) == 2 and q[0] == q[1][::-1] for q in incident.values())
    assert len(points) - len(incident) + len(facets) == 2
    return set(incident), strict


def edge(a, b):
    return min(a, b), max(a, b)


def connected(vertices, adjacency):
    root = next(iter(vertices))
    visited, queue = {root}, [root]
    for v in queue:
        fresh = set(adjacency[v]) - visited
        queue.extend(fresh)
        visited.update(fresh)
    return visited == vertices


def check_disk(facets, ids, face_ids, rim):
    assert tuple(ids[:3]) == rim and len(ids) == len(set(ids))
    assert set(ids) == set().union(*(set(facets[f]) for f in face_ids))
    assert len(face_ids) == len(set(face_ids))
    links = {v: defaultdict(set) for v in ids}
    incidence = defaultdict(list)
    for face_id in face_ids:
        face = facets[face_id]
        for a, b in pairwise((*face, face[0])):
            incidence[edge(a, b)].append(face_id)
        for i, v in enumerate(face):
            a, b = face[i - 1], face[(i + 1) % len(face)]
            assert b not in links[v][a]
            links[v][a].add(b)
            links[v][b].add(a)
    assert len(ids) - len(incidence) + len(face_ids) == 1
    assert all(len(fs) in (1, 2) for fs in incidence.values())
    boundary = {e for e, fs in incidence.items() if len(fs) == 1}
    assert boundary == set(combinations(sorted(rim), 2))
    neighbors = {f: [] for f in face_ids}
    for fs in incidence.values():
        if len(fs) == 2:
            a, b = fs
            neighbors[a].append(b)
            neighbors[b].append(a)
    assert connected(set(face_ids), neighbors)
    for vertex, link in links.items():
        degrees = [len(adjacent) for adjacent in link.values()]
        assert all(d in (1, 2) for d in degrees)
        assert degrees.count(1) == (2 if vertex in rim else 0)
        assert connected(set(link), link)
    return incidence


def check_decomposition(solid, ridges):
    facets = solid['facets']
    vertices, cells = solid['cell_vertices'], solid['cell_faces']
    assert solid['names'][:4] == ['c', 'r1', 'r2', 'd']
    assert list(map(len, vertices)) == [28, 28, 11, 11]
    assert list(map(len, cells)) == [51, 51, 17, 17]
    interior = [v for row in vertices for v in row[3:]]
    assert len(interior) == len(set(interior)) and set(interior) == set(range(4, len(solid['points'])))

    owner = {}
    incidence = defaultdict(list)
    for cell, (ids, faces, rim) in enumerate(zip(vertices, cells, RIMS, strict=True)):
        local = check_disk(facets, ids, faces, rim)
        for face in faces:
            assert face not in owner
            owner[face] = cell
        for e, inside in local.items():
            incidence[e].extend(inside)
    assert set(owner) == set(range(len(facets)))
    assert set(incidence) == ridges and all(len(faces) == 2 for faces in incidence.values())
    seams = {e for e, (a, b) in incidence.items() if owner[a] != owner[b]}
    assert seams == set(combinations(range(4), 2))

    guards = {}
    required = set()
    for cell, neighbor in GUARDS:
        seam = edge(*RIMS[cell][:2])
        assert seam in seams and seam not in required
        required.add(seam)
        cap_face, = [i for i in incidence[seam] if owner[i] == cell]
        guard, = [i for i in incidence[seam] if owner[i] == neighbor]
        assert cap_face != guard == cells[neighbor][0]
        assert len(facets[guard]) == 3
        tip, = set(facets[guard]) - set(seam)
        assert tip not in vertices[cell]
        guards[cell] = dict(cell=cell, seam=seam, cap_face=cap_face, guard_face=guard,
                            guard_cell=neighbor, guard_tip=tip)
    assert required == {(0, 1), (2, 3)}
    return guards


def main():
    if not __debug__:
        raise SystemExit('Run without -O.')
    sys.set_int_max_str_digits(1_000_000)
    raw = gzip.decompress(SOLID.read_bytes())
    solid = json.loads(raw)
    assert serialize(construct()) == raw
    print('The solid is rebuilt exactly from recipe.json and the strong cap; '
          f'SHA-256 of the decompressed solid.json.gz: {sha256(raw).hexdigest()}.', flush=True)
    points = [tuple(map(Fraction, p)) for p in solid['points']]
    facets = solid['facets']
    assert solid['faces'] == facets
    assert len(points) == len(set(points)) == len(set(solid['names'])) == 70
    assert Counter(map(len, facets)) == {3: 136}
    ridges, strict = supports(points, facets)
    assert len(ridges) == 204 and strict == 9112
    guards = check_decomposition(solid, ridges)
    print('70 extreme vertices, 204 ridges, 136 triangular facets, '
          '9112 strict support signs; four disks, six seams, distinct guards on c r1 and d r2.', flush=True)
    subprocess.run([sys.executable, '-B', str(HERE / 'strong.py'), str(SOLID), str(HERE)], check=True)
    weak.check_cells(solid, HERE, guards)
    for line in recheck_weak.check(solid, json.loads((HERE / 'weak-certificate.json').read_bytes())):
        print(line, flush=True)
    print('Verified all local conditions for the tetrahedral counting argument.', flush=True)


if __name__ == '__main__':
    main()
