"""Check the 349-path/200-fan strong-cap certificate on the two strong caps of the 118-vertex body.

In each strong cap the template face XUr lies inside a coplanar quadrilateral face of the body,
XDUr0 in cap 0 and WETr1 in cap 1. The certificate is checked on the cap that keeps only the
subtriangle XUr0 (WTr1) of that quadrilateral; the interior hinges and their lines are the same
as in the body. The cover of the rim-rooted forests is read from strong_cap/.
"""
import argparse
import gzip
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from flint import arb, ctx, fmpq

HERE = Path(__file__).resolve().parent


def read_solid(path):
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == ".gz" else data


def cycle_edges(face):
    return {tuple(sorted((u, v))) for u, v in zip(face, face[1:] + face[:1])}


def check_cell(task):
    root, solid_file, cell = task
    sys.path[:0] = [str(root.parent / 'python'), str(root / 'strong_cap'), str(HERE)]
    from chart import cross3, dot, geometry, sub
    from durer import certify
    from hinges import Mesh, overlap

    ctx.prec = 6144
    certify.N = 4096
    data = read_solid(solid_file)
    solid = json.loads(data)
    cap = json.loads((root / 'strong_cap/cap.json').read_bytes())
    cover_dir = root / 'strong_cap'
    top = json.loads((cover_dir / 'topology.json').read_bytes())
    assert top['faces'] == cap['faces'] and top['rim'] == [0, 1, 2]
    assert [set(e) for e in top['edges']] == [set(e) for e in cap['edges']]
    ids, face_ids = solid['cell_vertices'][cell], solid['cell_faces'][cell]
    assert len(ids) == len(set(ids)) == 43 and len(face_ids) == len(set(face_ids)) == 81
    points = [tuple(map(fmpq, row)) for row in solid['points']]
    actual = [solid['facets'][i] for i in face_ids]
    virtual = [[ids[v] for v in f] for f in top['faces']]
    ear, r = {ids[j] for j in (0, 1, 3)}, ids[3]
    aug, = (i for i, f in enumerate(virtual) if set(f) == ear)
    quad = actual[aug]
    assert len(quad) == 4 and len(set(quad)) == 4 and ear < set(quad)
    extra, = set(quad) - ear
    assert extra not in ids
    assert all(set(actual[i]) == set(f) for i, f in enumerate(virtual) if i != aug)
    # The real cut can only cross genuine hinges. XU is a lost boundary edge; Xr and Ur remain hinges.
    assert cycle_edges(virtual[aug]) - cycle_edges(quad) == {tuple(sorted(ids[:2]))}
    assert set(quad) == {ids[0], ids[1], r, extra}
    a, b, c, d = [points[v] for v in quad]
    n = cross3(sub(b, a), sub(c, a))
    assert dot(n, n) > 0 and dot(n, sub(d, a)) == 0
    assert all(dot(n, cross3(sub(points[quad[(i+1)%4]], points[quad[i]]),
                             sub(points[quad[(i+2)%4]], points[quad[i]]))) > 0 for i in range(4))

    def inner_edges(faces):
        incidence = defaultdict(list)
        for i, f in enumerate(faces):
            for e in cycle_edges(f):
                incidence[e].append(i)
        assert all(len(f) <= 2 for f in incidence.values())
        return {e: tuple(pair) for e, pair in incidence.items() if len(pair) == 2}
    assert inner_edges(actual) == inner_edges(virtual)
    # Relative interiors of these virtual faces lie in the corresponding distinct true faces.
    world = [tuple(arb(x) for x in points[i]) for i in ids]
    for f in top['faces']:
        a, b, c = [world[i] for i in f]
        normal = cross3(sub(b, a), sub(c, a))
        signs = [dot(normal, sub(p, a)) for j, p in enumerate(world) if j not in f]
        assert all(x > 0 for x in signs) or all(x < 0 for x in signs)
    mesh = Mesh(dict(numerators=world, outward_faces=top['faces']), 3072)
    paths = [json.loads(line) for line in (cover_dir/'paths.jsonl').read_text().splitlines()]
    assert len(paths) == 349
    failed_paths = []
    for index, row in enumerate(paths):
        seq = row['faces']
        assert len(seq) == len(set(seq)) == len(row['edges'])+1
        adjacency = defaultdict(list)
        for f, g, e in zip(seq, seq[1:], row['edges']):
            assert set(top['faces'][f]) & set(top['faces'][g]) == set(top['edges'][e])
            adjacency[f].append(g)
        _, placed = mesh.develop(adjacency, seq[0])
        if not any(overlap(placed[f], placed[g]) for f, g in [(seq[0], seq[-1]), *combinations(seq, 2)]):
            failed_paths.append(index)
    ctx.prec = 6144
    cert = certify.Certifier(geometry(cap, top, world, certify), 512)
    leaves = [json.loads(line) for line in (cover_dir/'leaves.jsonl').read_text().splitlines()]
    assert len(leaves) == 200
    failed_leaves = [i for i, leaf in enumerate(leaves) if not cert.leaf(leaf)[0]]
    report = dict(cell=cell, rim=ids[:3], actual_quadrilateral=quad, subtriangle=virtual[aug],
                  extra_vertex=extra, passed_paths=349-len(failed_paths), failed_paths=failed_paths,
                  passed_leaves=200-len(failed_leaves), failed_leaves=failed_leaves,
                  chart_bits=6144, fan_bits=4096, path_bits=3072, solid_sha256=sha256(data).hexdigest())
    print(json.dumps(report), flush=True)
    return report


def check_cover(root):
    """Replay the stored proof against the same 549 clauses checked on each metric."""
    drat = shutil.which('drat-trim')
    if not drat:
        sys.exit('This check requires drat-trim on PATH.')
    folder = root / 'strong_cap'
    sys.path.insert(0, str(folder))
    from check import Disk, ForestCNF, lines
    graph = Disk(json.loads((folder/'topology.json').read_text()))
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
    print('Strong-cap three-root forest cover verified.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('solid', type=Path, metavar='SOLID', help='rational solid in JSON or gzipped JSON')
    parser.add_argument('folder', type=Path, nargs='?', default=HERE,
                        help="directory holding strong_cap/ (default: this file's directory)")
    args = parser.parse_args()
    root = args.folder.resolve()
    if not (root / 'strong_cap/cap.json').is_file():
        raise SystemExit('Specify the directory holding strong_cap/ as the second argument.')
    solid = args.solid.resolve()
    check_cover(root)
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(check_cell, [(root, solid, cell) for cell in (0, 1)]))
    assert all(row['passed_paths'] == 349 and row['passed_leaves'] == 200 for row in results)
    digest = sha256(read_solid(solid)).hexdigest()
    assert all(row['solid_sha256'] == digest for row in results)
    print('Verified 349 paths and 200 fan clauses in each of the two strong caps.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(100000)
    main()
