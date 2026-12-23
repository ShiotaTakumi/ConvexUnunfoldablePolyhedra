"""The 62-vertex solid with 78 faces: count the spanning trees that contain none of the listed paths, with the ZDD
program of CountingNonoverlappingUnfoldings (spanning_tree_zdd, fetched and built by `make deps`, used unchanged; see
python/durer/zdd.py).

The graph is the graph of the polyhedron itself (62 vertices, 138 edges), and the program is the one of the paper
"The Number of Non-overlapping Unfoldings in Convex Polyhedra" (CCCG 2025): Phase 4 builds the ZDD of the spanning
trees (the cut edges), Phase 5 removes, for every path, the trees that cut none of the edges the path crosses.

  PYTHONPATH=../../../python python count.py

The graph and the edge sets go to build/vertex62-faces78-whole/ at the top of the repository, the summary to count.json here.
The number of spanning trees is also computed here by the matrix-tree theorem (exact integers) and compared.
"""
from fractions import Fraction as F
import gzip
import hashlib
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.append(str(HERE.parents[2] / 'vertex70/faces88/whole'))     # numbering.py
import numbering       # noqa: E402
from durer import zdd

WORK = HERE.parents[2] / 'build/vertex62-faces78-whole'
OUT = HERE / 'count.json'
SOLID = HERE.parent / 'solid.json.gz'
PATHS = HERE / 'paths.jsonl.gz'


def spanning_trees(n, edges):
    """The number of spanning trees of a connected graph: a cofactor of its Laplacian (Bareiss, exact)."""
    m = [[0] * (n - 1) for _ in range(n - 1)]
    for u, v in edges:
        for a, b in ((u, v), (v, u)):
            if a < n - 1:
                m[a][a] += 1
                if b < n - 1:
                    m[a][b] -= 1
    prev = 1
    for k in range(n - 2):
        assert m[k][k] != 0
        for i in range(k + 1, n - 1):
            for j in range(k + 1, n - 1):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return m[n - 2][n - 2]


if __name__ == '__main__':
    s = json.load(gzip.open(SOLID))
    pts = [tuple(F(x) for x in p) for p in s['points']]
    tri = numbering.orient(pts, [tuple(f) for f in s['faces']])
    edges = numbering.edge_list(pts, tri)       # the numbering of the list of paths
    eid = {e: i for i, e in enumerate(edges)}
    flat = {eid[tuple(sorted(e))] for e in s['flat_edges']}
    kept = [i for i in range(len(edges)) if i not in flat]
    new = {e: k for k, e in enumerate(kept)}
    # the edges that are not flat are exactly the sides of the 78 polygons
    sides = {tuple(sorted((f[k], f[(k + 1) % len(f)]))) for f in s['polygons'] for k in range(len(f))}
    assert sides == {edges[e] for e in kept}

    out = WORK / 'counting'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'polyhedron.grh').write_text(''.join('%d %d\n' % edges[e] for e in kept))
    text = gzip.open(PATHS).read()
    paths = [json.loads(line) for line in text.splitlines()]
    assert all(e in new for p in paths for e in p['edges']), 'a path crosses a flat edge'
    (out / 'edge_sets.jsonl').write_text(''.join(json.dumps(dict(edges=sorted(new[e] for e in p['edges']))) + '\n'
                                                 for p in paths))
    trees = spanning_trees(len(pts), [edges[e] for e in kept])
    print('vertices %d, edges %d, spanning trees %d (matrix-tree theorem), paths %d' % (len(pts), len(kept), trees, len(paths)),
          flush=True)
    start = time.time()
    r = zdd.run(out / 'polyhedron.grh', out / 'edge_sets.jsonl')
    assert r['vertices'] == len(pts) and r['edges'] == len(kept) and r['num_lines'] == len(paths)
    assert int(r['spanning_tree_count']) == trees, 'the ZDD and the matrix-tree theorem disagree'
    summary = dict(
        solid='vertex62/faces78/solid.json.gz (62 vertices, 78 faces, 138 edges)',
        note=('spanning_tree_zdd of CountingNonoverlappingUnfoldings, unchanged: the spanning trees of the graph of the '
              'polyhedron, minus those that cut no edge of a listed path'),
        vertices=r['vertices'], edges=r['edges'], spanning_trees=r['spanning_tree_count'],
        spanning_trees_matrix_tree=str(trees), paths=r['num_lines'], remaining=r['non_overlapping_count'],
        paths_sha256=hashlib.sha256(text).hexdigest())
    OUT.write_text(json.dumps(summary, indent=1) + '\n')
    print('remaining %s (%.0f s)' % (r['non_overlapping_count'], time.time() - start))
    print(OUT)
    sys.exit(0 if str(r['non_overlapping_count']) == '0' else 1)
