"""Check the 247-path/338-leaf strong-cap certificate on the two strong caps of the 100-vertex solid.

Both strong caps are the cap of strong_cap/cap.json with its corner x replaced, placed with true
triangular faces: cap 0 on the rim ABC and cap 1 on the rim CDA. The clauses are those of
strong_cap/paths.jsonl and strong_cap/leaves.jsonl. That they leave no rim-rooted forest is counted
exactly with a ZDD, by the tool cpp/survivor_loop of this repository (build it with `make build`).
"""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, pairwise
import json
from math import lcm
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from flint import arb, ctx, fmpq

HERE = Path(__file__).resolve().parent

DEFAULT_RIMS = ((0, 1, 2), (2, 3, 0))
DEFAULT_CELLS = (0, 1)
PATHS, LEAVES = 247, 338
FORESTS = 2247851612225363333449728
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
    assert len(paths) == PATHS and len(leaves) == LEAVES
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


def forest_count(vertices, edges):
    """The number of rim-rooted forests: the determinant of the Laplacian of the vertex graph with
    the rows and columns of the rim vertices 0, 1, 2 removed (Bareiss elimination, exact integers)."""
    n = vertices - 3
    D = [[0] * n for _ in range(n)]
    for u, v in edges:
        for a, b in ((u, v), (v, u)):
            if a >= 3:
                D[a - 3][a - 3] += 1
                if b >= 3:
                    D[a - 3][b - 3] -= 1
    previous = 1
    for i in range(n - 1):
        pivot = D[i][i]
        assert pivot > 0
        for j in range(i + 1, n):
            for k in range(i + 1, n):
                D[j][k], remainder = divmod(pivot * D[j][k] - D[j][i] * D[i][k], previous)
                assert remainder == 0
        previous = pivot
    return D[-1][-1]


def check_cover(root):
    """Count with a ZDD the rim-rooted forests that satisfy none of the clauses checked on each cap.

    The ZDD is that of the spanning trees of the vertex graph of the template that contain the rim
    edges 0-1 and 0-2: removing these two edges from such a tree gives a rim-rooted forest, and
    every rim-rooted forest arises once. A line {"edges": E} of the input removes the trees that
    contain no edge of E, so the lines [0] and [2] force the two rim edges, and the line of a path
    removes the forests that satisfy its clause; leaves.jsonl is read as in python/durer/cover.py.
    """
    folder = root / 'strong_cap'
    tool = root.parent / 'cpp/survivor_loop/build/survivor_loop'
    if not tool.is_file():
        sys.exit('This check requires cpp/survivor_loop/build/survivor_loop; run `make build` first.')
    cap = json.loads((folder / 'cap.json').read_text())
    faces = [tuple(f) for f in cap['faces']]
    edges = [tuple(sorted(e)) for e in cap['edges']]
    points = [tuple(map(Fraction, p)) for p in cap['points']]
    assert len(points) == 43 and len(faces) == 81 and len(edges) == len(set(edges)) == 123
    assert edges[:3] == [(0, 1), (1, 2), (0, 2)]
    number = {e: i for i, e in enumerate(edges)}
    incident = defaultdict(list)
    for f, (a, b, c) in enumerate(faces):
        for e in ((a, b), (b, c), (c, a)):
            incident[tuple(sorted(e))].append(f)
    assert set(incident) == set(edges)
    assert all(len(incident[e]) == (1 if i < 3 else 2) for i, e in enumerate(edges))
    forests = forest_count(len(points), edges)
    assert forests == FORESTS
    paths = records(folder / 'paths.jsonl')
    leaves = records(folder / 'leaves.jsonl')
    assert len(paths) == PATHS and len(leaves) == LEAVES
    assert all(3 <= row['v'] < len(points) for row in leaves)
    for row in paths:
        assert len(row['faces']) == len(set(row['faces'])) == len(row['edges']) + 1
        assert all(set(incident[edges[e]]) == {a, b}
                   for (a, b), e in zip(pairwise(row['faces']), row['edges'], strict=True))
    sets = sorted({tuple(sorted(set(row['edges']))) for row in paths}, key=lambda e: (len(e), e))
    # The tool reads a mesh with integer coordinates; with --rounds 0 it only counts.
    dxy = lcm(*(c.denominator for p in points for c in p[:2]))
    dz = lcm(*(p[2].denominator for p in points))
    hexa = lambda n: ('-' if n < 0 else '') + format(abs(n), 'x')
    mesh = ['# the strong-cap template, integer coordinates', f'vertices {len(points)}']
    mesh += [f'{v} {hexa(int(p[0] * dxy))} {hexa(int(p[1] * dxy))} {hexa(int(p[2] * dz))}'
             for v, p in enumerate(points)]
    mesh.append(f'faces {len(faces)}')
    for f, (a, b, c) in enumerate(faces):
        row = []
        for e in ((a, b), (b, c), (c, a)):
            e = tuple(sorted(e))
            other = [g for g in incident[e] if g != f]
            row.append(f'{number[e]} {other[0] if other else -1}')
        mesh.append(f'{f} {a} {b} {c} ' + ' '.join(row))
    mesh.append(f'edges {len(edges)}')
    mesh += [f'{e} {u} {v}' for e, (u, v) in enumerate(edges)]

    def left(work, lines, with_leaves):
        work.mkdir()
        (work / 'mesh.txt').write_text('\n'.join(mesh) + '\n')
        (work / 'polyhedron.grh').write_text(''.join(f'{u} {v}\n' for u, v in edges))
        (work / 'edge_sets_in.jsonl').write_text(''.join(json.dumps({'edges': list(e)}) + '\n' for e in lines))
        command = [str(tool), '--mesh', str(work / 'mesh.txt'), '--grh', str(work / 'polyhedron.grh'),
                   '--edge-sets', str(work / 'edge_sets_in.jsonl'), '--rounds', '0',
                   '--squeeze-log2', '128', '--prec', '1280', '--out-dir', str(work)]
        if with_leaves:
            command += ['--branch-filters', str(folder / 'leaves.jsonl')]
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        summary = json.loads((work / 'summary.json').read_text())
        assert summary['initial_lines'] == len(lines)
        assert summary.get('branch_filters_applied', 0) == (len(leaves) if with_leaves else 0)
        return int(summary['remaining'])

    with TemporaryDirectory() as tmp:
        assert left(Path(tmp) / 'rim', [(0,), (2,)], False) == forests
        assert left(Path(tmp) / 'cover', [(0,), (2,), *sets], True) == 0
    print(f'Strong-cap cover: {forests} rim-rooted forests (matrix-tree theorem and ZDD count); '
          f'{len(sets)} path edge sets and {len(leaves)} leaf clauses leave 0 of them (ZDD, exact count).',
          flush=True)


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
    print(f'Verified {PATHS} paths and {LEAVES} fan clauses in each of the two strong caps.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    if hasattr(sys, 'set_int_max_str_digits'):
        sys.set_int_max_str_digits(100_000)
    main()
