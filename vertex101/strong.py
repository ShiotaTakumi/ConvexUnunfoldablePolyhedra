"""Check the 349-path/200-fan strong-cap certificate on the two strong caps of the 101-vertex body.

Both strong caps are the cap of strong_cap/cap.json placed with true triangular faces: cap 0 on the
rim ABD and cap 1 on the rim CDB. The cover of the rim-rooted forests is read from strong_cap/.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
from hashlib import sha256
from itertools import combinations, pairwise
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from flint import arb, ctx, fmpq

HERE = Path(__file__).resolve().parent

DEFAULT_RIMS = ((0, 1, 3), (2, 3, 1))
DEFAULT_CELLS = (0, 1)
PATH_BITS = 3072
CHART_BITS = 6144
FAN_BITS = 4096
FAN_EXPONENT = 512


def records(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def solid_bytes(path):
    raw = path.read_bytes()
    return gzip.decompress(raw) if path.suffix == '.gz' else raw


def check_support(points, faces, cross, dot, sub):
    for face in faces:
        a, b, c = (points[i] for i in face)
        normal = cross(sub(b, a), sub(c, a))
        signs = [dot(normal, sub(p, a)) for i, p in enumerate(points) if i not in face]
        assert all(x > 0 for x in signs) or all(x < 0 for x in signs), face


def check_cell(root, solid, cell, rim):
    sys.path[:0] = [str(root.parent / 'python'), str(root / 'strong_cap'), str(HERE)]
    from chart import cross3, dot, geometry, sub
    from durer import certify
    from hinges import Mesh, overlap

    ctx.prec = CHART_BITS
    certify.N = FAN_BITS
    cover = root / 'strong_cap'
    topology = json.loads((cover / 'topology.json').read_text())
    cap = json.loads((cover / 'cap.json').read_text())
    assert topology['faces'] == cap['faces']
    assert len(topology['edges']) == len(cap['edges'])
    assert all(set(a) == set(b) for a, b in zip(topology['edges'], cap['edges']))
    assert topology['rim'] == [0, 1, 2]

    raw = solid_bytes(solid)
    data = json.loads(raw)
    assert len(data['cell_vertices']) == len(data['cell_faces'])
    assert data['facets'] == data.get('faces', data['facets'])
    ids, face_ids = data['cell_vertices'][cell], data['cell_faces'][cell]
    assert len(ids) == len(set(ids)) == 43 and tuple(ids[:3]) == rim
    assert len(face_ids) == len(set(face_ids)) == 81
    assert all(0 <= i < len(data['points']) for i in ids)
    assert all(0 <= i < len(data['facets']) for i in face_ids)
    actual = [frozenset(data['facets'][i]) for i in face_ids]
    assert all(len(data['facets'][i]) == 3 for i in face_ids)
    assert len(set(actual)) == len(actual)
    assert set(actual) == {frozenset(ids[v] for v in face) for face in cap['faces']}

    local = [tuple(fmpq(q) for q in data['points'][v]) for v in ids]
    assert len(set(local)) == 43
    check_support(local, cap['faces'], cross3, dot, sub)
    world = [tuple(arb(q) for q in point) for point in local]
    mesh = Mesh(dict(numerators=world, outward_faces=cap['faces']), PATH_BITS)
    paths = records(cover / 'paths.jsonl')
    leaves = records(cover / 'leaves.jsonl')
    assert len(paths) == 349 and len(leaves) == 200
    failed_paths = []
    for i, row in enumerate(paths):
        faces = row['faces']
        assert len(faces) == len(set(faces)) == len(row['edges']) + 1
        adjacency = defaultdict(list)
        for (a, b), edge in zip(pairwise(faces), row['edges'], strict=True):
            assert set(cap['faces'][a]) & set(cap['faces'][b]) == set(topology['edges'][edge])
            adjacency[a].append(b)
        _, placed = mesh.develop(adjacency, faces[0])
        if not any(overlap(placed[a], placed[b]) for a, b in [(faces[0], faces[-1]), *combinations(faces, 2)]):
            failed_paths.append(i)
    # Mesh developments set their own precision; the fan chart needs CHART_BITS.
    ctx.prec = CHART_BITS
    cert = certify.Certifier(geometry(cap, topology, world, certify), FAN_EXPONENT)
    failed_fans = [i for i, row in enumerate(leaves) if not cert.leaf(row)[0]]
    return dict(cell=cell, rim=rim, solid_sha256=sha256(raw).hexdigest(),
                paths=len(paths), fans=len(leaves), failed_paths=failed_paths,
                failed_fans=failed_fans, path_bits=PATH_BITS, chart_bits=CHART_BITS,
                fan_bits=FAN_BITS, fan_scale_exponent=-FAN_EXPONENT)


def run_cell(args):
    return check_cell(*args)


def check_cover(root):
    """Replay the stored proof against the same 549 clauses checked on each cap."""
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
    parser.add_argument('solid', type=Path, nargs='?', default=HERE / 'solid.json.gz',
                        metavar='SOLID', help='rational solid in JSON or gzipped JSON')
    parser.add_argument('folder', type=Path, nargs='?', default=HERE,
                        help="directory holding strong_cap/ (default: this file's directory)")
    parser.add_argument('--cells', type=int, nargs=2, default=DEFAULT_CELLS)
    parser.add_argument('--rim', type=int, nargs=3, action='append')
    options = parser.parse_args()
    root = options.folder.resolve()
    if not (root / 'strong_cap/cap.json').is_file():
        raise SystemExit('Specify the directory holding strong_cap/ as the second argument.')
    rims = tuple(tuple(x) for x in options.rim) if options.rim else DEFAULT_RIMS
    if len(rims) != len(options.cells):
        parser.error('Supply one --rim per cell.')
    check_cover(root)
    jobs = [(root, options.solid.resolve(), cell, rim)
            for cell, rim in zip(options.cells, rims, strict=True)]
    with ProcessPoolExecutor(len(jobs)) as pool:
        rows = list(pool.map(run_cell, jobs))
    for row in rows:
        print(json.dumps(row), flush=True)
    if any(row['failed_paths'] or row['failed_fans'] for row in rows):
        raise SystemExit(1)
    digest = sha256(solid_bytes(options.solid.resolve())).hexdigest()
    assert all(row['solid_sha256'] == digest for row in rows)
    print('Verified 349 paths and 200 fan clauses in each of the two strong caps.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(100_000)
    main()
