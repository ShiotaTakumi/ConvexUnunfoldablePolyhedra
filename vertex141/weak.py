#!/usr/bin/env python3
"""Verify the two weak guarded cells of the 141-vertex construction.

The guard triangle is contained in the true quadrilateral face.  Its auxiliary
diagonals stay glued, so every certified triangle overlap is an overlap of
two true faces in the original polyhedron.
"""
import argparse
from fractions import Fraction
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load_geometry(root):
    path = root / 'weak_cap/verify_polygons.py'
    spec = importlib.util.spec_from_file_location('weak_geometry', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def same_polygon(face, expected):
    return any(tuple(order[i:] + order[:i]) == tuple(expected)
               for order in (face, face[::-1]) for i in range(len(face)))


def contained(points, quadrilateral, triangle, cross, sub):
    a, b, c = (points[v] for v in quadrilateral[:3])
    normal = cross(sub(b, a), sub(c, a))
    assert all(sum(normal[i] * (points[v][i] - a[i]) for i in range(3)) == 0 for v in quadrilateral)
    for vertex in triangle:
        assert all(sum(normal[i] * cross(sub(points[v], points[u]), sub(points[vertex], points[u]))[i]
                       for i in range(3)) >= 0
                   for u, v in zip(quadrilateral, quadrilateral[1:] + quadrilateral[:1]))


def check_cell(solid, case, cell, tip, geometry, bits):
    ids = solid['cell_vertices'][cell]
    faces = [tuple(face) for face in case['faces']] + [(1, 0, 11)]
    points = [tuple(map(Fraction, solid['points'][vertex])) for vertex in [*ids, tip]]
    assert len(ids) == 11 and len(points) == 12
    for source_face, actual_id in zip(case['faces'], solid['cell_faces'][cell], strict=True):
        expected = tuple(ids[index] for index in source_face)
        assert same_polygon(solid['facets'][actual_id], expected)
    guard = tuple(ids[index] for index in (1, 0)) + (tip,)
    quadrilateral = solid['facets'][solid['cell_faces'][0][0]]
    assert len(quadrilateral) == 4 and set(guard) <= set(quadrilateral)
    all_points = [tuple(map(Fraction, row)) for row in solid['points']]
    contained(all_points, quadrilateral, guard, geometry.cross, geometry.sub)
    triangles, dual, glue, diagonals = geometry.fan_triangulation(faces)
    assert len(triangles) == 18 and len(dual) == 21 and len(diagonals) == 4
    guard_face = len(faces) - 1
    forced, = [i for i, edge in enumerate(dual) if guard_face in edge]
    paths = list(map(tuple, case['evidence']))
    original = [i for i, face in enumerate(faces) for _ in range(len(face) - 2)]
    assert len(paths) == 186
    for path in paths:
        assert len(set(path)) == len(path) and len(path) >= 3
        assert all(0 <= t < len(triangles) for t in path)
        assert original[path[0]] != original[path[-1]]
    development = geometry.Develop(points, triangles, bits)
    minimal, unresolved, guard_paths, margin = geometry.certified_paths(
        paths, development, glue, len(triangles) - 1, 1, Fraction(1),
    )
    assert unresolved == 0 and margin is not None
    from trees import enumerate_trees
    total, masks = enumerate_trees(tuple(dual), forced)
    assert total == geometry.tree_count(len(faces), dual) == 10_264
    all_trees = (1 << total) - 1
    covered = 0
    for clause in minimal:
        through = all_trees
        for edge, mask in enumerate(masks):
            if clause & (1 << edge):
                through &= mask
        covered |= through
    assert covered == all_trees
    return dict(cell=cell, tip=tip, quadrilateral=quadrilateral, trees=total,
                paths=len(paths), minimal_paths=len(minimal), guard_paths=guard_paths,
                interval_bits=bits, minimum_margin_log2=margin.bit_length() - 1 - bits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solid', type=Path)
    parser.add_argument('folder', type=Path, nargs='?', default=HERE)
    parser.add_argument('--bits', type=int, default=4096)
    args = parser.parse_args()
    sys.path.insert(0, str(HERE))
    geometry = load_geometry(args.folder)
    solid = json.loads(args.solid.read_text())
    assert len(solid['points']) == 141 and solid['facets'] == solid['faces']
    case = json.loads((args.folder / 'weak_cap/cap.json').read_text())
    rows = [check_cell(solid, case, 3, 1, geometry, args.bits),
            check_cell(solid, case, 4, solid['cell_vertices'][0][3], geometry, args.bits)]
    print(json.dumps(dict(source_sha256=sha256(args.solid.read_bytes()).hexdigest(), cells=rows), indent=2))


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O.')
    main()
