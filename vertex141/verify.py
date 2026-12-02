"""Check the rational hull, the five disks and the local certificates for all unfoldings."""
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

RINGS = ((0, 3, 1, 2), (0, 4, 2), (2, 4, 1), (0, 3, 4), (3, 1, 4))


def check_hull(solid):
    points = list(map(homogeneous, solid["points"]))
    faces = solid["facets"]
    assert solid["faces"] == faces and len(points) == len(set(points)) == 141
    assert Counter(map(len, faces)) == {3: 260, 4: 9}
    normals, incident, ridges = [], defaultdict(list), defaultdict(list)
    strict = 0
    for face_id, face in enumerate(faces):
        assert len(set(face)) == len(face) and all(0 <= v < len(points) for v in face)
        a, b, c = (points[v] for v in face[:3])
        normal = primitive(cross(direction(a, b), direction(a, c)))
        plane = primitive(tuple(x * a[3] for x in normal) + (-dot(normal, a[:3]),))
        normals.append(normal)
        for v, p in enumerate(points):
            sign = dot(plane, p)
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
    assert strict == 37_113 and len(incident) == 141 and len(ridges) == 408
    assert all(any(dot(a, cross(b, c)) for a, b, c in combinations(row, 3))
               for row in incident.values())
    for sides in ridges.values():
        (u, v, left), (w, x, right) = sides
        assert (u, v) == (x, w) and any(cross(normals[left], normals[right]))
    assert len(points) - len(ridges) + len(faces) == 2
    return ridges


def check_disks(solid, ridges):
    owner = {}
    for cell, (face_ids, ring) in enumerate(zip(solid["cell_faces"], RINGS, strict=True)):
        assert len(face_ids) == len(set(face_ids)) == (81 if cell < 3 else 13)
        vertices = set()
        incidence = Counter()
        for f in face_ids:
            assert f not in owner
            owner[f] = cell
            facet = solid["facets"][f]
            vertices.update(facet)
            incidence.update(key(u, v) for u, v in edges(facet))
        assert vertices == set(solid["cell_vertices"][cell]) | set(ring)
        assert all(count in (1, 2) for count in incidence.values())
        assert {e for e, count in incidence.items() if count == 1} == {key(u, v) for u, v in edges(ring)}
        assert len(vertices) - len(incidence) + len(face_ids) == 1
        neighbors = defaultdict(set)
        for e, count in incidence.items():
            if count == 2:
                (_, _, f), (_, _, g) = ridges[e]
                neighbors[f].add(g)
                neighbors[g].add(f)
        seen, queue = {face_ids[0]}, [face_ids[0]]
        while queue:
            for f in neighbors[queue.pop()] - seen:
                seen.add(f)
                queue.append(f)
        assert seen == set(face_ids)
    assert set(owner) == set(range(269))
    seams = {e: {owner[f] for _, _, f in sides} for e, sides in ridges.items()}
    seams = {e: cells for e, cells in seams.items() if len(cells) == 2}
    assert len(seams) == 8 and seams[(0, 3)] == {0, 3} and seams[(1, 3)] == {0, 4}
    assert all(solid["cell_faces"][0][0] in [row[2] for row in ridges[e]]
               for e in ((0, 3), (1, 3)))
    print("141 extreme vertices, 408 ridges, 269 facets, 37113 strict support signs; "
          "five disks, eight seams, two distinct guard edges.", flush=True)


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
    print("Verified all local conditions for the five-cap counting argument.")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O.")
    main()
