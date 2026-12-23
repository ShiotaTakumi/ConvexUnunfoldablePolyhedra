"""The 62-vertex solid with 78 faces: check with interval arithmetic that the two end faces of every listed path overlap.

This is certify.py of the 70-vertex solid with 88 faces (vertex70/faces88/whole/) with the names of this solid and with
one line changed: the rational witness point w is rounded to a grid that is 512 bits finer (see the line marked FINER
GRID).  In the affine coordinates of the first face, which this program uses, the triangles of this solid have sides
of length up to 2^161, and against such a side a point is much closer than its orientation suggests; with the coarser
grid the test fails for 7,073 of the 34,812 paths.  The test of the point is unchanged.
numbering.py and mope_enum/ are those of vertex70/faces88/whole/.

paths.jsonl.gz lists 34,812 paths of faces (found without interval arithmetic by a search that is not part of the
argument).  This tool tests each of them with the code of mope_enum/ (copied unchanged from the repository
UnunfoldablePolyhedra of one of the authors): the faces of the path are laid in the plane of the first face with
intervals (mpmath.iv), and a rational point w of that plane is shown to lie strictly inside a triangle of the first face
and strictly inside a triangle of the last face, by the six orientations having intervals above 0.  The point w is found
with ordinary arithmetic, but it is only ever tested with intervals, so no rounded decision enters.

The faces are placed in two ways, and a path counts as certified only when both agree:
  route A  mope_enum.unfolding.PathUnfolder: rotations about the hinges in space (Rodrigues)
  route B  mope_enum.recheck: every face in its own orthonormal frame, joined by rotations in the plane
The faces are the 78 polygons of ../solid.json.gz (exactly planar; mope_enum triangulates them exactly), the hinges the
edges the path crosses.  The path itself is checked to be a simple path of the dual graph.

What this does not check: that the paths are minimal (not needed to remove trees), the count of the ZDD (count.py), and
that the solid is a convex polyhedron with these faces (convex.py).

  python certify.py [JOBS] [PREC]    JOBS processes (default: the number of cores), intervals of PREC bits (default 4096)
The record of every path (its triangles, the point w, the margins) goes to build/vertex62-faces78-whole/certify.jsonl.gz at the
top of the repository, the summary to certify.json here.  Needs mpmath.
"""
from fractions import Fraction as F
import gzip
import hashlib
import json
import multiprocessing
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.append(str(HERE.parents[2] / 'vertex70/faces88/whole'))     # numbering.py and mope_enum/
import numbering       # noqa: E402

WORK = HERE.parents[2] / 'build/vertex62-faces78-whole'
OUT = HERE / 'certify.json'
SOLID = HERE.parent / 'solid.json.gz'
PATHS = HERE / 'paths.jsonl.gz'
CHUNK = 100
G = {}      # the state of a worker


def setup(prec):
    """Load the solid into mope_enum and number its polygons and edges as the list of paths does."""
    import mpmath
    from mpmath import iv
    from mope_enum import judge, recheck, unfolding
    from mope_enum.polyhedron import Polyhedron, dot, sub
    iv.prec = prec          # after the imports: mope_enum.recheck sets its own precision when it is loaded

    s = json.load(gzip.open(SOLID))
    pts = [tuple(F(x) for x in p) for p in s['points']]
    tri = numbering.orient(pts, [tuple(f) for f in s['faces']])
    edges = numbering.edge_list(pts, tri)       # the numbering of the list of paths
    eid = {e: i for i, e in enumerate(edges)}
    flat = {eid[tuple(sorted(e))] for e in s['flat_edges']}
    P = Polyhedron([list(p) for p in pts], s['polygons'])
    assert P.planar and P.n == len(pts) and P.m == len(s['polygons'])
    # the edges of the polyhedron are exactly the edges of the triangulated solid that are not flat
    assert set(P.edges) == {edges[e] for e in range(len(edges)) if e not in flat}
    # the list numbers the polygons by their first triangle: the classes of triangles joined by the flat edges
    parent = list(range(len(tri)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owner = {}
    for i, f in enumerate(tri):
        for k in range(3):
            owner.setdefault(tuple(sorted((f[k], f[(k + 1) % 3]))), []).append(i)
    for e, fs in owner.items():
        if eid[e] in flat:
            parent[find(fs[0])] = find(fs[1])
    number, vertices = {}, {}
    for i, f in enumerate(tri):
        vertices.setdefault(number.setdefault(find(i), len(number)), set()).update(f)
    by_vertices = {frozenset(vs): f for f, vs in enumerate(P.faces)}
    face_of = [by_vertices[frozenset(vertices[p])] for p in range(len(number))]
    assert sorted(face_of) == list(range(P.m))
    G.update(mpmath=mpmath, iv=iv, judge=judge, recheck=recheck, unfolding=unfolding, dot=dot, sub=sub, P=P,
             frames=recheck.LocalFrames(P), face_of=face_of, hinge_of=[P.edge_id.get(e) for e in edges], prec=prec)


def orientation(p, q, x):
    return (q[0] - p[0]) * (x[1] - p[1]) - (q[1] - p[1]) * (x[0] - p[0])


def log2(x):
    return float(G['mpmath'].log(x, 2)) if x > 0 else None


def candidate(A, B):
    """A point that seems to lie inside a triangle of A and a triangle of B, as far inside as possible (not rigorous:
    the middles of the intervals).  Returns (the least of its six orientations, triangle of A, triangle of B, x, y)."""
    mp = G['mpmath']
    best = None
    mid = lambda T: [(mp.mpf(x.iv[0].mid), mp.mpf(x.iv[1].mid)) for x in T]
    for ta, TA in A:
        a = mid(TA)
        for tb, TB in B:
            b = mid(TB)
            poly = list(a)
            for i in range(3):
                poly = G['judge']._clip(poly, b[i], b[(i + 1) % 3])
                if not poly:
                    break
            if len(poly) < 3:
                continue
            w = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
            least = min(orientation(T[i], T[(i + 1) % 3], w) for T in (a, b) for i in range(3))
            if least > 0 and (best is None or least > best[0]):
                best = (least, ta, TA, tb, TB, w)
    return best


def certify(path):
    """The record of one path: ok, and what was shown."""
    mp, iv, P = G['mpmath'], G['iv'], G['P']
    faces = [G['face_of'][p] for p in path['polys']]
    hinges = [G['hinge_of'][e] for e in path['edges']]
    G['judge'].check_path(P, faces, hinges)         # a simple path of the dual graph; raises otherwise
    k = len(faces) - 1
    unf = G['unfolding'].PathUnfolder(P, faces[0])
    for j in range(1, k + 1):
        unf.push(hinges[j - 1], faces[j])
    with mp.workprec(G['prec']):
        best = candidate(unf.triangles(0), unf.triangles(k))
        if best is None:
            return dict(ok=False, faces=k + 1, reason='no point found inside both end faces')
        least, ta, TA, tb, TB, w = best
        # round the point to a grid much finer than its distance from the sides; only the tests below count
        bits = max(64, 96 - int(mp.floor(mp.log(least, 2)))) + 512       # FINER GRID (the only change in the computation)
        num = [int(mp.nint(mp.ldexp(c, bits))) for c in w]
    al, be = F(num[0], 2 ** bits), F(num[1], 2 ** bits)
    # route A: the six orientations, with intervals
    wi = (iv.mpf(al.numerator) / al.denominator, iv.mpf(be.numerator) / be.denominator)
    vals = [orientation(T[i].iv, T[(i + 1) % 3].iv, wi) for T in (TA, TB) for i in range(3)]
    ok_a = all(v.a > 0 for v in vals)
    # route B: the same point, the faces placed again in another way
    w3 = unf.to_3d(al, be)
    f0, fk = faces[0], faces[-1]
    on_plane = G['dot'](P.normal[f0], G['sub'](w3, P.V[P.faces[f0][0]])) == 0
    triangles = tuple(ta) in P.tris[f0] and tuple(tb) in P.tris[fk]
    placed = G['recheck'].place_path(P, G['frames'], faces, hinges)
    wb = G['frames'].local(f0, w3)
    ok_b = (G['recheck'].strictly_inside([placed[f0][v] for v in ta], wb)
            and G['recheck'].strictly_inside([placed[fk][v] for v in tb], wb))
    return dict(ok=bool(ok_a and ok_b and on_plane and triangles), route_a=bool(ok_a), route_b=bool(ok_b),
                faces=k + 1, tri_a=list(ta), tri_b=list(tb), bits=bits, w=[hex(num[0]), hex(num[1])],
                margin_log2=log2(mp.mpf(min(v.a for v in vals))), width_log2=log2(mp.mpf(max(v.delta for v in vals))))


def chunk(job):
    start, paths = job
    return start, [certify(p) for p in paths]


if __name__ == '__main__':
    jobs = int(sys.argv[1]) if len(sys.argv) > 1 else os.cpu_count()
    prec = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
    text = gzip.open(PATHS).read()
    paths = [json.loads(line) for line in text.splitlines()]
    todo = [(i, paths[i:i + CHUNK]) for i in range(0, len(paths), CHUNK)]
    print('paths %d, %d at a time, %d bits' % (len(paths), jobs, prec), flush=True)
    start, last, records = time.time(), 0.0, [None] * len(paths)
    with multiprocessing.Pool(jobs, setup, (prec,)) as pool:
        for n, (i, rs) in enumerate(pool.imap_unordered(chunk, todo), 1):
            records[i:i + len(rs)] = rs
            if time.time() - last > 60 or n == len(todo):
                last = time.time()
                print('%d / %d paths, %.0f s' % (min(n * CHUNK, len(paths)), len(paths), last - start), flush=True)
    WORK.mkdir(parents=True, exist_ok=True)
    detail = WORK / 'certify.jsonl.gz'
    with gzip.open(detail, 'wt') as f:
        for p, r in zip(paths, records):
            f.write(json.dumps(dict(edges=p['edges'], polys=p['polys'], **r)) + '\n')
    good = [r for r in records if r['ok']]
    by_faces = {}
    for r in records:
        c = by_faces.setdefault(r['faces'], [0, 0])
        c[0] += 1
        c[1] += r['ok']
    summary = dict(
        solid='vertex62/faces78/solid.json.gz (62 vertices, 78 faces), height factor 2^-528',
        note=('interval arithmetic (mpmath.iv) with the placement code of mope_enum; a path is certified when a rational '
              'point lies strictly inside a triangle of each end face, in two ways of placing the faces'),
        prec_bits=prec, paths=len(paths), certified=len(good), not_certified=len(paths) - len(good),
        not_certified_lines=[i + 1 for i, r in enumerate(records) if not r['ok']][:1000],
        paths_by_faces={k: by_faces[k][0] for k in sorted(by_faces)},
        certified_by_faces={k: by_faces[k][1] for k in sorted(by_faces)},
        least_margin_log2=min(r['margin_log2'] for r in good) if good else None,
        greatest_width_log2=max((r['width_log2'] for r in good if r['width_log2'] is not None), default=None),
        greatest_point_bits=max((r['bits'] for r in good), default=None),
        paths_sha256=hashlib.sha256(text).hexdigest())
    OUT.write_text(json.dumps(summary, indent=1) + '\n')
    print('certified %d / %d (%.0f s, %d processes)' % (len(good), len(paths), time.time() - start, jobs))
    print(detail)
    print(OUT)
    sys.exit(0 if len(good) == len(paths) else 1)
