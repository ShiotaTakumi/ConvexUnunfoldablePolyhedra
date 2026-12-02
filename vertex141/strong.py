"""Certify the three 43-vertex strong caps in the 141-vertex construction.

Each cap is obtained by extending its local X vertex along the Xr hinge ray.
The checker reverses that extension and reuses the finite cover in strong_cap/.
Cell 0 has a coplanar quadrilateral ear: its virtual XUr subtriangle is
contained in that face. The internal hinge shared by the two ears stays on Xr.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import gzip
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from flint import arb, ctx, fmpq


def read(path):
    return json.loads(Path(path).read_text())


from construct import BASE, add, subtract as sub, scale, dot, cross
from chart import geometry as strong_chart


def check_quadrilateral_ear(face, ids, points):
    """The cyclic convex quadrilateral contains the virtual old XUr face."""
    x, u, r = (ids[i] for i in (0, 1, 3))
    assert len(face) == 4 and {x, u, r} <= set(face)
    a, b, c, d = (points[i] for i in face)
    normal = cross(sub(b, a), sub(c, a))
    assert dot(normal, normal) > 0 and dot(normal, sub(d, a)) == 0
    cycle = [points[i] for i in face]
    signed = [dot(normal, cross(sub(q, p), sub(s, p)))
              for p, q, s in zip(cycle, cycle[1:]+cycle[:1], cycle[2:]+cycle[:2])]
    assert all(v > 0 for v in signed) or all(v < 0 for v in signed)
    # A triangle whose three vertices are vertices of a convex face is contained in it.
    return next(v for v in face if v not in {x, u, r})


def check_cell(args):
    root, solid_path, cell = args
    root, solid_path = Path(root), Path(solid_path)
    sys.path[:0] = [str(root.parent / 'python'), str(root / 'strong_cap')]
    from durer import certify
    from hinges import Mesh, overlap
    ctx.prec = 6144
    certify.N = 4096
    topology = read(root / 'strong_cap/topology.json')
    cap = read(root / 'strong_cap/cap.json')
    solid = read(solid_path)
    points = [tuple(map(Fraction, p)) for p in solid['points']]
    ids, face_ids = solid['cell_vertices'][cell], solid['cell_faces'][cell]
    assert len(ids) == len(set(ids)) == 43 and len(face_ids) == len(set(face_ids)) == 81
    assert topology['faces'] == cap['faces']
    assert len(topology['edges']) == len(cap['edges'])
    assert all(set(a) == set(b) for a, b in zip(topology['edges'], cap['edges']))
    assert {tuple(face) for face in cap['faces'] if 0 in face} == {(0, 1, 3), (2, 0, 3)}
    actual = [solid['facets'][i] for i in face_ids]
    old = {ids[i] for i in (0, 1, 3)}
    if cell == 0:
        ears = [f for f in actual if old <= set(f)]
        assert len(ears) == 1
        ear_vertex = check_quadrilateral_ear(ears[0], ids, points)
        expected = {frozenset(ids[i] for i in f) for f in cap['faces'] if set(f) != {0, 1, 3}}
        assert expected <= {frozenset(f) for f in actual if f != ears[0]}
    else:
        assert {frozenset(ids[i] for i in f) for f in cap['faces']} == {frozenset(f) for f in actual}
        ear_vertex = None
    lam = fmpq(solid['lambdas'][cell])
    assert lam > 1
    local = [tuple(fmpq(q.numerator, q.denominator) for q in points[i]) for i in ids]
    full_x, r = local[0], local[3]
    old_x = add(r, scale(1/lam, sub(full_x, r)))
    assert cross(sub(full_x, r), sub(old_x, r)) == (0, 0, 0)
    assert dot(sub(full_x, old_x), sub(full_x, r)) > 0
    local[0] = old_x
    world = [tuple(arb(q) for q in p) for p in local]
    for face in cap['faces']:
        a, b, c = (world[i] for i in face)
        normal = cross(sub(b, a), sub(c, a))
        signs = [dot(normal, sub(p, a)) for i, p in enumerate(world) if i not in face]
        assert all(s > 0 for s in signs) or all(s < 0 for s in signs)
    mesh = Mesh(dict(numerators=world, outward_faces=cap['faces']), 3072)
    paths = [json.loads(s) for s in (root/'strong_cap/paths.jsonl').read_text().splitlines() if s]
    for row in paths:
        faces = row['faces']
        assert len(faces) == len(set(faces)) == len(row['edges']) + 1
        adjacency = defaultdict(list)
        for a, b, edge in zip(faces, faces[1:], row['edges']):
            assert set(cap['faces'][a]) & set(cap['faces'][b]) == set(topology['edges'][edge])
            adjacency[a].append(b)
        _, placed = mesh.develop(adjacency, faces[0])
        assert any(overlap(placed[a], placed[b]) for a, b in [(faces[0], faces[-1]), *combinations(faces, 2)])
    # Mesh used 3072-bit arithmetic for the path developments.
    ctx.prec = 6144
    certificate = certify.Certifier(strong_chart(cap, topology, world, certify), 512)
    leaves = [json.loads(s) for s in (root/'strong_cap/leaves.jsonl').read_text().splitlines() if s]
    assert len(paths) == 349 and len(leaves) == 200
    assert all(certificate.leaf(row)[0] for row in leaves)
    report = dict(cell=cell, paths=len(paths), leaves=len(leaves),
                  ear_vertex=ear_vertex, path_bits=3072, chart_bits=6144, fan_bits=4096)
    print(json.dumps(report), flush=True)
    return report


def check_cover(root):
    drat = shutil.which('drat-trim')
    if not drat:
        sys.exit('This check requires drat-trim on PATH.')
    folder = root / 'strong_cap'
    sys.path.insert(0, str(folder))
    from check import Disk, ForestCNF, lines
    graph = Disk(read(folder/'topology.json'))
    assert graph.count() == 2247851612225363333449728
    cnf = ForestCNF(graph)
    clauses = [cnf.avoid_leaf(graph.leaf(r)) for r in lines(folder/'leaves.jsonl')]
    clauses += [cnf.avoid_path(graph.path(r)) for r in lines(folder/'paths.jsonl')]
    assert len(clauses) == 549
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        cnf.write(work/'cover.cnf', clauses)
        proof = work/'cover.drat'
        proof.write_bytes(gzip.decompress((folder/'coverage.drat.gz').read_bytes()))
        run = subprocess.run([drat, str(work/'cover.cnf'), str(proof)],
                             text=True, capture_output=True, check=True)
    assert 's VERIFIED' in run.stdout.splitlines()
    print('Strong-cap three-root forest cover verified.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solid', type=Path)
    parser.add_argument('folder', type=Path, nargs='?', default=BASE)
    options = parser.parse_args()
    root = options.folder.resolve()
    check_cover(root)
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(check_cell, [(root, options.solid.resolve(), cell) for cell in range(3)]))
    assert len(rows) == 3
    print('Verified 349 paths and 200 fan clauses in each of the three strong caps.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    main()
