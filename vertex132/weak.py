#!/usr/bin/env python3
"""Verify the guarded weak cap of the 132-vertex construction."""
import argparse
from fractions import Fraction
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load_geometry(root):
    path = root / "weak_cap/verify_polygons.py"
    spec = importlib.util.spec_from_file_location("weak_geometry", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def same_polygon(face, expected):
    return any(tuple(order[i:] + order[:i]) == tuple(expected)
               for order in (face, face[::-1]) for i in range(len(face)))


def check(solid, case, geometry, bits):
    cell = 3
    ids = solid["cell_vertices"][cell]
    tip = solid["cell_vertices"][0][3]
    assert len(ids) == 11
    for source, actual_id in zip(case["faces"], solid["cell_faces"][cell], strict=True):
        assert same_polygon(solid["facets"][actual_id], tuple(ids[i] for i in source))
    # The weak rim (Y,r,s) maps to (X,U,T); its guard is the actual XUr face.
    guard = (ids[0], ids[1], tip)
    guard_faces = [i for i, face in enumerate(solid["facets"]) if same_polygon(face, guard)]
    assert len(guard_faces) == 1 and guard_faces[0] == solid["cell_faces"][0][0]
    faces = [tuple(face) for face in case["faces"]] + [(1, 0, 11)]
    points = [tuple(map(Fraction, solid["points"][v])) for v in [*ids, tip]]
    triangles, dual, glue, diagonals = geometry.fan_triangulation(faces)
    assert len(triangles) == 18 and len(dual) == 21 and len(diagonals) == 4
    paths = list(map(tuple, case["evidence"]))
    original = [i for i, face in enumerate(faces) for _ in range(len(face) - 2)]
    assert len(paths) == 186
    for path in paths:
        assert len(set(path)) == len(path) and len(path) >= 3
        assert all(0 <= triangle < len(triangles) for triangle in path)
        assert original[path[0]] != original[path[-1]]
    development = geometry.Develop(points, triangles, bits)
    minimal, unresolved, guard_paths, margin = geometry.certified_paths(
        paths, development, glue, len(triangles) - 1, 1, Fraction(1))
    assert unresolved == 0 and margin is not None
    from trees import enumerate_trees
    forced, = [i for i, edge in enumerate(dual) if len(faces) - 1 in edge]
    total, masks = enumerate_trees(tuple(dual), forced)
    assert total == geometry.tree_count(len(faces), dual) == 10_264
    all_trees, covered = (1 << total) - 1, 0
    for clause in minimal:
        through = all_trees
        for edge, mask in enumerate(masks):
            if clause & (1 << edge):
                through &= mask
        covered |= through
    assert covered == all_trees
    return dict(cell=cell, guard_face=guard_faces[0], guard=guard, trees=total,
                paths=len(paths), minimal_paths=len(minimal), guard_paths=guard_paths,
                interval_bits=bits, minimum_margin_log2=margin.bit_length() - 1 - bits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("solid", type=Path)
    parser.add_argument("folder", type=Path, nargs="?", default=HERE)
    parser.add_argument("--bits", type=int, default=4096)
    args = parser.parse_args()
    root = args.folder.resolve()
    sys.path.insert(0, str(HERE))
    geometry = load_geometry(root)
    solid = json.loads(args.solid.read_text())
    assert len(solid["points"]) == 132 and solid["facets"] == solid["faces"]
    case = json.loads((root / "weak_cap/cap.json").read_text())
    print(json.dumps(dict(source_sha256=sha256(args.solid.read_bytes()).hexdigest(),
                          weak=check(solid, case, geometry, args.bits)), indent=2))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O.")
    main()
