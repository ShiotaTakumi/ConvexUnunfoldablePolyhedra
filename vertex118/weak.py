#!/usr/bin/env python3
"""Verify the four weak guarded caps of the 118-vertex construction."""
import argparse
from fractions import Fraction
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BITS = 4096


def load_geometry(root):
    path = root / 'weak_cap/verify_polygons.py'
    spec = importlib.util.spec_from_file_location('weak_geometry', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def same_polygon(face, expected):
    return any(tuple(order[i:] + order[:i]) == tuple(expected)
               for order in (face, face[::-1]) for i in range(len(face)))


def contained(points, quadrilateral, triangle, geometry):
    a, b, c = (points[v] for v in quadrilateral[:3])
    normal = geometry.cross(geometry.sub(b, a), geometry.sub(c, a))
    assert geometry.dot(normal, normal) > 0
    assert all(geometry.dot(normal, geometry.sub(points[v], a)) == 0 for v in quadrilateral)
    a, b, c = (points[v] for v in triangle)
    tri_normal = geometry.cross(geometry.sub(b, a), geometry.sub(c, a))
    assert geometry.dot(tri_normal, tri_normal) > 0
    for u, v in zip(quadrilateral, quadrilateral[1:] + quadrilateral[:1]):
        direction = geometry.sub(points[v], points[u])
        assert all(geometry.dot(normal, geometry.cross(direction, geometry.sub(points[w], points[u]))) >= 0
                   for w in triangle)


def separating_axis(development, a, b, first, last):
    calc = development.calc
    first = [first[v] for v in development.faces[a]]
    last = [last[v] for v in development.faces[b]]
    for i, (p, q) in enumerate(((first, last), (last, first))):
        for j, (u, v) in enumerate(zip(p, p[1:] + p[:1])):
            edge = calc.sub_point(v, u)
            upper = max(calc.cross(edge, calc.sub_point(w, u))[1] for w in q)
            if upper <= 0:
                return [i, j]
    return None


def check_cell(solid, world, case, cell, strong, tip, geometry):
    from trees import enumerate_trees

    ids = solid['cell_vertices'][cell]
    faces = [tuple(face) for face in case['faces']] + [(1, 0, 11)]
    points = [world[vertex] for vertex in [*ids, tip]]
    assert len(ids) == 11 and len(set([*ids, tip])) == 12
    for source_face, actual_id in zip(case['faces'], solid['cell_faces'][cell], strict=True):
        assert same_polygon(solid['facets'][actual_id], tuple(ids[index] for index in source_face))
    guard = (ids[1], ids[0], tip)
    guard_world_face = solid['cell_faces'][strong][0]
    quadrilateral = solid['facets'][guard_world_face]
    assert len(quadrilateral) == 4 and set(guard) <= set(quadrilateral)
    assert any(set((a, b)) == set(guard[:2]) for a, b in
               zip(quadrilateral, quadrilateral[1:] + quadrilateral[:1]))
    incident_weak = [f for f in solid['cell_faces'][cell] if set(guard[:2]) <= set(solid['facets'][f])]
    assert len(incident_weak) == 1
    contained(world, quadrilateral, guard, geometry)
    triangles, dual, glue, diagonals = geometry.fan_triangulation(faces)
    assert len(triangles) == 18 and len(dual) == 21 and len(diagonals) == 4
    guard_face = len(faces) - 1
    guard_triangle = len(triangles) - 1
    forced, = [i for i, edge in enumerate(dual) if guard_face in edge]
    paths = list(map(tuple, case['evidence']))
    original = [i for i, face in enumerate(faces) for _ in range(len(face) - 2)]
    assert len(paths) == 186 and len({min(p, p[::-1]) for p in paths}) == 186
    development = geometry.Develop(points, triangles, BITS)
    total, masks = enumerate_trees(tuple(dual), forced)
    assert total == geometry.tree_count(len(faces), dual) == 10_264
    all_trees = (1 << total) - 1
    covered = 0
    witness_masks = set()
    minimum = None
    failed = []
    guard_paths = 0
    for number, path in enumerate(paths):
        assert len(set(path)) == len(path) and len(path) >= 3
        assert all(0 <= t < len(triangles) for t in path)
        a, b = path[0], path[-1]
        assert original[a] != original[b]
        guard_used = guard_triangle in (a, b)
        guard_paths += guard_used
        through = all_trees
        clause = 0
        for left, right in zip(path, path[1:]):
            e = glue[left, right]
            if e is not None:
                through &= masks[e]
                clause |= 1 << e
        first, last = development.ends(path)
        margin = development.overlap(a, b, first, last)
        if not margin:
            failed.append((number, path, guard_used, through,
                           separating_axis(development, a, b, first, last)))
            continue
        witness_masks.add(clause)
        minimum = margin if minimum is None else min(minimum, margin)
        covered |= through

    remainder = all_trees ^ covered
    failed_details = [dict(path_index=i, path=p, uses_guard=g,
                           uncovered_trees_using_path=(m & remainder).bit_count(),
                           separating_axis=axis)
                      for i, p, g, m, axis in failed]
    result = dict(cell=cell, strong_cell=strong, tip=tip, guard_world_face=guard_world_face,
                  guard_triangle=guard, quadrilateral=quadrilateral, trees=total, paths=len(paths),
                  certified_paths=len(paths)-len(failed), guard_paths=guard_paths,
                  certified_guard_paths=guard_paths-sum(row[2] for row in failed),
                  separated_paths=sum(row[4] is not None for row in failed),
                  minimal_paths=sum(not any(a != b and (a & b) == b for b in witness_masks)
                                    for a in witness_masks),
                  uncovered_trees=remainder.bit_count(), interval_bits=BITS,
                  minimum_margin_log2=None if minimum is None else minimum.bit_length()-1-BITS,
                  failed_paths=failed_details)
    if remainder:
        example = (remainder & -remainder).bit_length() - 1
        tree = [dual[i] for i, mask in enumerate(masks) if (mask >> example) & 1]
        result['uncovered_example_true_dual_tree'] = tree
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solid', type=Path)
    parser.add_argument('folder', type=Path, nargs='?', default=HERE,
                        help="directory holding weak_cap/ (default: this file's directory)")
    args = parser.parse_args()
    root = args.folder.resolve()
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(100_000)
    sys.path.insert(0, str(HERE))
    geometry = load_geometry(root)
    solid = json.loads(args.solid.read_text())
    assert len(solid['points']) == 118 and solid['facets'] == solid['faces']
    case = json.loads((root / 'weak_cap/cap.json').read_text())
    world = [tuple(map(Fraction, row)) for row in solid['points']]
    pairs = [(2, 0, 1), (3, 0, solid['cell_vertices'][0][3]),
             (4, 1, 3), (5, 1, solid['cell_vertices'][1][3])]
    cells = [check_cell(solid, world, case, cell, strong, tip, geometry)
             for cell, strong, tip in pairs]
    record = dict(source_sha256=sha256(args.solid.read_bytes()).hexdigest(), cells=cells)
    print(json.dumps(record, indent=2))
    return int(any(row['failed_paths'] or row['uncovered_trees'] for row in cells))


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O.')
    sys.exit(main())
