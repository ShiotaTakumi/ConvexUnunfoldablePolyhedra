"""Check the 349-path/200-fan strong-cap certificate in the 132-vertex body.

Cells 0 and 1 are affine images of the cap after moving its X vertex to the
wide-ear position, so their actual coordinates are the certificate chart.
Cell 2 was subsequently extended along X--r when the convex body was closed;
there we reverse just that extension before applying the same chart.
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

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(Path(path).read_text())


def check_cover(root):
    drat = shutil.which('drat-trim')
    if not drat:
        raise SystemExit('drat-trim is required.')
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


def local_chart(solid, cell):
    ids = solid['cell_vertices'][cell]
    local = [tuple(fmpq(Fraction(q).numerator, Fraction(q).denominator) for q in solid['points'][v])
             for v in ids]
    # The final cap alone uses an X--r extension to close the global solid.
    if cell == 2:
        from vectors import add, scale, subtract
        lam = fmpq(solid['lambdas'][cell])
        assert lam > 1
        local[0] = add(local[3], scale(1 / lam, subtract(local[0], local[3])))
    return local


def check_cell(args):
    solid_path, cell, root = args
    root = Path(root)
    sys.path[:0] = [str(root.parent / 'python'), str(root / 'strong_cap'), str(HERE)]
    from vectors import cross, dot, subtract as sub
    from durer import certify
    from hinges import Mesh, overlap
    from chart import geometry as strong_chart
    ctx.prec = 6144
    certify.N = 4096
    topology = read(root / 'strong_cap/topology.json')
    cap = read(root / 'strong_cap/cap.json')
    assert topology['faces'] == cap['faces']
    assert len(topology['edges']) == len(cap['edges'])
    assert all(set(a) == set(b) for a, b in zip(topology['edges'], cap['edges']))
    # X has one interior hinge, X--r, and exactly its two incident cap faces.
    assert {tuple(face) for face in cap['faces'] if 0 in face} == {(0, 1, 3), (2, 0, 3)}
    assert {tuple(sorted(edge)) for edge in cap['edges'] if 0 in edge} == {(0, 1), (0, 2), (0, 3)}
    solid = read(solid_path)
    ids, face_ids = solid['cell_vertices'][cell], solid['cell_faces'][cell]
    assert len(ids) == len(set(ids)) == 43 and len(face_ids) == len(set(face_ids)) == 81
    actual = {frozenset(solid['facets'][i]) for i in face_ids}
    expected = {frozenset(ids[v] for v in face) for face in cap['faces']}
    assert actual == expected
    local = local_chart(solid, cell)
    world = [tuple(arb(q) for q in p) for p in local]
    for face in cap['faces']:
        a, b, c = (world[i] for i in face)
        normal = cross(sub(b, a), sub(c, a))
        signs = [dot(normal, sub(p, a)) for i, p in enumerate(world) if i not in face]
        assert all(x > 0 for x in signs) or all(x < 0 for x in signs)
    mesh = Mesh(dict(numerators=world, outward_faces=cap['faces']), 3072)
    paths = [json.loads(s) for s in (root / 'strong_cap/paths.jsonl').read_text().splitlines() if s]
    for row in paths:
        faces = row['faces']
        assert len(faces) == len(set(faces)) == len(row['edges']) + 1
        adjacency = defaultdict(list)
        for a, b, edge in zip(faces, faces[1:], row['edges']):
            assert set(cap['faces'][a]) & set(cap['faces'][b]) == set(topology['edges'][edge])
            adjacency[a].append(b)
        _, placed = mesh.develop(adjacency, faces[0])
        assert any(overlap(placed[a], placed[b]) for a, b in [(faces[0], faces[-1]), *combinations(faces, 2)])
    # Mesh developments set their own precision; the fan chart needs 6144 bits.
    ctx.prec = 6144
    cert = certify.Certifier(strong_chart(cap, topology, world, certify), 512)
    leaves = [json.loads(s) for s in (root / 'strong_cap/leaves.jsonl').read_text().splitlines() if s]
    assert len(paths) == 349 and len(leaves) == 200
    assert all(cert.leaf(row)[0] for row in leaves)
    result = dict(cell=cell, inverse_extension=(cell == 2), paths=len(paths), leaves=len(leaves),
                  path_bits=3072, chart_bits=6144, fan_bits=4096)
    print(json.dumps(result), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('solid', type=Path)
    parser.add_argument('folder', type=Path, nargs='?', default=HERE,
                        help='directory holding strong_cap/ (default: this file\'s directory)')
    parser.add_argument('--skip-cover', action='store_true')
    options = parser.parse_args()
    root = options.folder.resolve()
    if not (root / 'strong_cap/cap.json').is_file():
        raise SystemExit('Specify the directory holding strong_cap/ as the second argument.')
    if not options.skip_cover:
        check_cover(root)
    with ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(check_cell, [(options.solid, c, root) for c in range(3)]))
    assert len(rows) == 3
    print('Verified the 349 paths and 200 fan clauses in all three strong caps.')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O.')
    main()
