"""Verify the two weak guarded caps of the 70-vertex construction.

Cell 2 (rim c r1 d, designated edge c r1) and cell 3 (rim d r2 c, designated edge d r2) are read from the
solid itself: all their faces are triangles. The guard of each cap is the triangle across the
designated edge, which is the first face of the neighbouring strong cap. The saved proof paths of
weak-certificate.json are replayed on the actual coordinates: every path must have overlapping end
faces, and the paths together must exclude every spanning tree of the local dual graph that
contains the guard link.
"""
import argparse
from fractions import Fraction
from functools import lru_cache
import gzip
from hashlib import sha256
import importlib.util
from itertools import pairwise
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BITS = 4096
# (cell, neighbouring strong cell holding the guard, proof paths, spanning trees)
CASES = ((2, 0, 151, 63800), (3, 1, 151, 63800))


def read(path):
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == '.gz' else data


def load(root):
    scripts = root / 'weak_cap'
    spec = importlib.util.spec_from_file_location('weak_geometry', scripts / 'verify_polygons.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    from tree_cover import EdgeFamilies, edge_order
    return module, EdgeFamilies, edge_order


def edges(face):
    return {tuple(sorted(e)) for e in pairwise((*face, face[0]))}


def get_cap(solid, cell):
    """The points and faces of a weak cap in local numbering (rim 0, 1, 2), followed by its guard:
    the face of the solid across the designated edge (rim vertices 0 and 1), as the last face."""
    ids = solid['cell_vertices'][cell]
    cap_ids = solid['cell_faces'][cell]
    facets = solid['facets']
    if 'faces' in solid:
        assert solid['faces'] == facets
    assert len(ids) == len(set(ids)) == 11 and len(cap_ids) == len(set(cap_ids)) == 17
    assert set(ids) == set().union(*(set(facets[f]) for f in cap_ids))
    assert all(len(facets[f]) == len(set(facets[f])) == 3 for f in cap_ids)
    seam = tuple(sorted(ids[:2]))
    unique_face, = [f for f in cap_ids if seam in edges(facets[f])]
    guard_id, = [i for i, g in enumerate(facets)
                 if i not in cap_ids and seam in edges(g)]
    guard_face = facets[guard_id]
    assert len(guard_face) == len(set(guard_face)) == 3
    tip, = set(guard_face) - set(seam)
    assert tip not in ids
    guard_cell, = [i for i, fs in enumerate(solid['cell_faces']) if guard_id in fs]
    assert guard_cell != cell
    order = [*ids, tip]
    index = {v: i for i, v in enumerate(order)}
    faces = [tuple(index[v] for v in facets[f]) for f in [*cap_ids, guard_id]]
    points = [tuple(map(Fraction, solid['points'][v])) for v in order]
    return points, faces, dict(cell=cell, seam=seam, cap_face=unique_face,
                               guard_face=guard_id, guard_cell=guard_cell, guard_tip=tip)


def first_tree(families, root):
    selected = []
    while root > 1:
        edge, omit, keep = families.nodes[root]
        if omit:
            root = omit
        else:
            selected.append(edge)
            root = keep
    assert root == 1
    return selected


def test_cap(points, faces, seed_paths, geometry, family_type, reorder, bits):
    """Remove from all guarded local dual spanning trees those that contain the hinges of a path
    whose two end faces overlap; return what remains."""
    triangles, dual, glue, diagonals = geometry.fan_triangulation(faces)
    cap_incidence = geometry.incidence(faces[:-1])
    assert set(e for e, rows in cap_incidence.items() if len(rows) == 1) == {(0, 1), (0, 2), (1, 2)}
    assert all(len(rows) in (1, 2) for rows in cap_incidence.values())
    assert len(points) - 1 - len(cap_incidence) + len(faces) - 1 == 1
    guard = len(faces) - 1
    guard_link, = [edge for edge in dual if guard in edge]
    owner = [i for i, face in enumerate(faces) for _ in range(len(face) - 2)]
    ordered = reorder(dual)
    ordered_index = {edge: i for i, edge in enumerate(ordered)}
    families = family_type()
    root, state_count = families.all_trees(len(faces), ordered)
    total = families.count(root)
    assert total == geometry.tree_count(len(faces), dual)
    development = geometry.Develop(points, triangles, bits)
    coverage = {}
    minimum = None

    @lru_cache(None)
    def certify(path):
        assert len(path) >= 2 and len(set(path)) == len(path)
        assert all(0 <= face < len(triangles) for face in path)
        assert owner[path[0]] != owner[path[-1]]
        hinges = {ordered_index[dual[e]] for a, b in pairwise(path) if (e := glue[a, b]) is not None}
        margin = development.overlap(path[0], path[-1], *development.ends(path))
        return tuple(sorted(hinges)), margin

    def use(path):
        nonlocal root, minimum
        path = min(path, path[::-1])
        hinges, margin = certify(path)
        if margin:
            minimum = margin if minimum is None else min(minimum, margin)
            if hinges not in coverage:
                coverage[hinges] = path
                root = families.avoid(root, hinges)
        return bool(margin)

    paths = [tuple(p) for p in seed_paths]
    assert len({min(p, p[::-1]) for p in paths}) == len(paths)
    failed = [i for i, path in enumerate(paths) if not use(path)]
    count = families.count(root)
    uncovered_example = [ordered[i] for i in first_tree(families, root)] if count else None
    return dict(face_count=len(faces), triangles=len(triangles), true_dual_edges=len(dual),
                auxiliary_diagonals=len(diagonals), trees=total, state_count=state_count,
                seed_paths=len(paths), failed_seed_paths=failed, uncovered_trees=count,
                uncovered_example=uncovered_example, interval_bits=bits,
                minimum_margin_log2=minimum.bit_length() - 1 - bits if minimum else None)


def check_cells(solid, root=HERE, guards=None):
    """Replay weak-certificate.json on cells 2 and 3 of the solid.

    `guards`, if given, maps each weak cell to the guard found by the check of the decomposition;
    the guard found here must be the same."""
    geometry, families, reorder = load(root)
    evidence = json.loads((root / 'weak-certificate.json').read_bytes())
    assert evidence['bits'] == BITS
    assert [row['cell'] for row in evidence['cells']] == [case[0] for case in CASES]
    for (cell, neighbor, paths, trees), saved in zip(CASES, evidence['cells'], strict=True):
        points, faces, context = get_cap(solid, cell)
        assert context['guard_cell'] == neighbor
        assert context['guard_face'] == solid['cell_faces'][neighbor][0]
        assert all(saved[key] == (list(context[key]) if key == 'seam' else context[key])
                   for key in ('cell', 'seam', 'guard_face', 'guard_cell', 'guard_tip'))
        if guards is not None:
            assert context == guards[cell]
        assert len(saved['proof_paths']) == paths and saved['trees'] == trees
        result = test_cap(points, faces, saved['proof_paths'], geometry, families, reorder, BITS)
        assert result['trees'] == trees and result['seed_paths'] == paths
        assert result['auxiliary_diagonals'] == 0 and result['triangles'] == len(faces)
        assert not result['failed_seed_paths'] and not result['uncovered_trees']
        print(json.dumps(dict(**context, paths=paths, trees=trees, uncovered_trees=0,
                              bits=BITS, minimum_margin_log2=result['minimum_margin_log2'])),
              flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solid', type=Path, nargs='?', default=HERE / 'solid.json.gz',
                        help='rational solid in JSON or gzipped JSON')
    parser.add_argument('folder', type=Path, nargs='?', default=HERE,
                        help="directory holding weak_cap/ and weak-certificate.json "
                             "(default: this file's directory)")
    args = parser.parse_args()
    check_cells(json.loads(read(args.solid)), args.folder.resolve())
    print('Verified the guarded covers of the two weak caps.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O.')
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(100_000)
    main()
