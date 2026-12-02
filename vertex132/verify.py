"""Check the rational hull and four cap disks of the 132-vertex solid."""
import gzip
import json
import os
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from construct import BASE, HERE, build
from geometry import cross, direction, dot, edges, homogeneous, key, primitive

RINGS = ((0, 1, 2), (0, 3, 2), (2, 3, 1), (0, 1, 3))


def check_hull(solid):
    points, faces = list(map(homogeneous, solid["points"])), solid["facets"]
    assert solid["faces"] == faces and len(points) == len(set(points)) == 132
    assert Counter(map(len, faces)) == {3: 252, 4: 4}
    normals, incident, ridges, strict = [], defaultdict(list), defaultdict(list), 0
    for face_id, face in enumerate(faces):
        assert len(set(face)) == len(face) and all(0 <= v < len(points) for v in face)
        a, b, c = (points[v] for v in face[:3])
        normal = primitive(cross(direction(a, b), direction(a, c)))
        plane = primitive(tuple(x * a[3] for x in normal) + (-dot(normal, a[:3]),))
        normals.append(normal)
        for v, point in enumerate(points):
            sign = dot(plane, point)
            if v in face:
                assert sign == 0
                incident[v].append(normal)
            else:
                assert sign < 0
                strict += 1
        for u, v in edges(face):
            edge_vector = direction(points[u], points[v])
            assert all(dot(normal, cross(edge_vector, direction(points[u], points[w]))) > 0
                       for w in face if w not in (u, v))
            ridges[key(u, v)].append((u, v, face_id))
    assert strict == 33_020 and len(incident) == 132 and len(ridges) == 386
    assert all(any(dot(a, cross(b, c)) for a, b, c in combinations(row, 3)) for row in incident.values())
    for sides in ridges.values():
        (u, v, left), (w, x, right) = sides
        assert (u, v) == (x, w) and any(cross(normals[left], normals[right]))
    assert len(points) - len(ridges) + len(faces) == 2
    return ridges


def check_disks(solid, ridges):
    owner = {}
    for cell, (face_ids, ring) in enumerate(zip(solid["cell_faces"], RINGS, strict=True)):
        assert len(face_ids) == len(set(face_ids)) == (81 if cell < 3 else 13)
        vertices, incidence = set(), Counter()
        for face_id in face_ids:
            assert face_id not in owner
            owner[face_id] = cell
            face = solid["facets"][face_id]
            vertices.update(face)
            incidence.update(key(u, v) for u, v in edges(face))
        assert vertices == set(solid["cell_vertices"][cell]) | set(ring)
        assert all(count in (1, 2) for count in incidence.values())
        assert {edge for edge, count in incidence.items() if count == 1} == {key(u, v) for u, v in edges(ring)}
        assert len(vertices) - len(incidence) + len(face_ids) == 1
        neighbors = defaultdict(set)
        for edge, count in incidence.items():
            if count == 2:
                (_, _, f), (_, _, g) = ridges[edge]
                neighbors[f].add(g)
                neighbors[g].add(f)
        seen, queue = {face_ids[0]}, [face_ids[0]]
        while queue:
            for f in neighbors[queue.pop()] - seen:
                seen.add(f)
                queue.append(f)
        assert seen == set(face_ids)
    assert set(owner) == set(range(256))
    seams = {edge: {owner[f] for _, _, f in sides} for edge, sides in ridges.items()}
    seams = {edge: cells for edge, cells in seams.items() if len(cells) == 2}
    expected = {(0, 1): {0, 3}, (0, 2): {0, 1}, (1, 2): {0, 2},
                (0, 3): {1, 3}, (2, 3): {1, 2}, (1, 3): {2, 3}}
    assert seams == expected
    guard = (0, 1, solid["cell_vertices"][0][3])
    guard_face = solid["cell_faces"][0][0]
    assert tuple(solid["facets"][guard_face]) == guard
    # XU has the strong triangular guard on one side and a weak-cap face on the other.
    xu_sides = ridges[key(0, 1)]
    assert {side[2] for side in xu_sides} == {guard_face, solid["cell_faces"][3][0]}
    assert {owner[side[2]] for side in xu_sides} == {0, 3}
    assert set(guard[:2]) == set(RINGS[3][:2])
    print("132 extreme vertices, 386 ridges, 252 triangular and 4 quadrilateral facets, "
          "33020 strict support signs; four disks, six seams, one actual triangular weak guard.", flush=True)


def main():
    saved = gzip.decompress((HERE / "solid.json.gz").read_bytes())
    data = build(json.loads((HERE / "construction.json").read_text()))
    assert json.dumps(data).encode() == saved
    check_disks(data, check_hull(data))
    with TemporaryDirectory() as tmp:
        solid = Path(tmp) / "solid.json"
        solid.write_bytes(saved)
        for script in ("strong.py", "weak.py"):
            subprocess.run([sys.executable, str(HERE / script), str(solid), str(BASE)],
                           check=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    print("Verified all local conditions for the four-cap counting argument.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O.")
    main()
