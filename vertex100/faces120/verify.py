"""Check the 100-vertex solid with 120 faces.

1. flatten.py rebuilds solid.json.gz from the 100-vertex solid of the parent directory and flat.json.
2. Exact rationals: the 120 polygons of the solid are the faces of the convex hull of its 100
   points (each polygon lies in a supporting plane that contains no other point, and is strictly
   convex), and they are the 196 triangles of the parent solid glued along the flat edges.
3. The triangulated solid (the 196 triangles, 76 pairs of them coplanar) satisfies the local
   conditions of the 100-vertex solid: the clauses of paths.jsonl and leaves.jsonl hold on the two
   strong caps and leave no rim-rooted forest (ZDD count), and the saved paths of the parent
   directory hold on the two weak caps and exclude every local spanning tree (checked twice).
   An edge unfolding of the solid with 120 faces is an unfolding of the triangulated solid along
   a spanning tree that contains no flat edge.

The flat edges are inside the caps, so the decomposition into four caps and the counting argument
on the tetrahedron are those of the 100-vertex solid (docs/vertex100.md).
"""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
import importlib.util
from itertools import combinations, pairwise
import json
from math import lcm
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
REPO = PARENT.parent
sys.path[:0] = [str(HERE), str(PARENT), str(PARENT / 'strong_cap'), str(REPO / 'python')]

from flint import arb, ctx, fmpq  # noqa: E402
import flatten  # noqa: E402
import recheck_weak  # noqa: E402
import strong  # noqa: E402
import weak  # noqa: E402

SOLID = HERE / 'solid.json.gz'
FACES = {3: 58, 4: 50, 5: 10, 6: 2}
FLAT = {'strong': 31, 'weak': 7}
PATHS, LEAVES = 239, 344
PATH_BITS, CHART_BITS, FAN_BITS, FAN_EXPONENT = strong.PATH_BITS, strong.CHART_BITS, strong.FAN_BITS, strong.FAN_EXPONENT


def parent_checks():
    """The checker of the parent directory (verify.py there), for its hull and decomposition checks."""
    spec = importlib.util.spec_from_file_location('vertex100_verify', PARENT / 'verify.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_hull(solid, base, checks):
    points = [tuple(map(Fraction, p)) for p in solid['points']]
    polygons = solid['polygons']
    assert len(points) == len(set(points)) == 100
    # the hull check of the parent directory accepts polygons: supporting planes, strictly convex
    # faces, three independent face normals at every vertex, every edge on exactly two faces, Euler
    ridges, strict = checks.supports(points, polygons)
    sizes = Counter(map(len, polygons))
    assert sizes == FACES and len(polygons) == 120 and len(ridges) == 218 and strict == 11564
    # the polygons are the triangles of the parent solid, glued along the flat edges
    assert solid['facets'] == solid['faces'] == base.solid['facets']
    assert all(solid[key] == base.solid[key] for key in ('names', 'cell_vertices', 'cell_faces'))
    triangles = {frozenset(f) for f in solid['facets']}
    flat = {tuple(e) for e in solid['flat_edges']}
    old = {tuple(sorted(e)) for f in solid['facets'] for e in pairwise((*f, f[0]))}
    assert len(triangles) == 196 and len(old) == 294 and len(flat) == 76
    assert ridges | flat == old and not ridges & flat
    assert sum(len(c) - 2 for c in polygons) == 196
    assert all(sum(f <= set(c) for f in triangles) == len(c) - 2 for c in polygons)
    assert not any(set(e) <= {0, 1, 2, 3} for e in flat)
    # only heights changed: every point moved along the normal of its cap, the frame did not move
    moved = 0
    for cell in range(4):
        for v in base.ids[cell][3:]:
            shift = flatten.sub(tuple(flatten.rational(c) for c in solid['points'][v]), base.points[v])
            assert flatten.cross(shift, base.normal[cell]) == (0, 0, 0)
            moved += shift != (0, 0, 0)
    assert solid['points'][:4] == base.solid['points'][:4] and moved == 76
    print('100 extreme vertices, 218 ridges, 120 facets (58 triangles, 50 quadrilaterals, 10 pentagons, '
          '2 hexagons), 11564 strict support signs; the facets are the 196 triangles of the 100-vertex '
          'solid glued along 76 flat edges; 76 vertices moved, each along the normal of its cap.', flush=True)
    return old


def geometry(cap, top, world, cert, flat):
    """The chart of a strong cap for durer.certify, as geometry() of ../chart.py, except that the
    gradient polygon of a vertex is taken over the merged faces: across an edge of `flat` (pairs of
    local vertices; coplanar by check_hull) the gradient is the same and is listed once. The
    polygon of the remaining gradients must be strictly convex."""
    from chart import cross2, cross3, dot, rational, sub, unit
    flat = {frozenset(e) for e in flat}
    origin = world[0]
    u, v = sub(world[1], origin), sub(world[2], origin)
    span = dot(u, u).sqrt()
    e1 = unit(u)
    e3 = unit(cross3(u, v))
    e2 = cross3(e3, e1)
    moved = [tuple(dot(sub(p, origin), axis) / span for axis in (e1, e2, e3)) for p in world]
    plan = [p[:2] for p in moved]
    assert all(cross2(sub(plan[b], plan[a]), sub(plan[i], plan[a])) > 0
               for a, b in ((0, 1), (1, 2), (2, 0)) for i in range(3, len(plan)))
    zeta = [p[2] * 2**512 for p in moved]

    def dy(x):
        return cert.Dy(cert.Dy.frac(rational(x.lower())).lo, cert.Dy.frac(rational(x.upper())).hi)

    class EnclosedCap(cert.Cap):
        pass
    c = object.__new__(EnclosedCap)
    c.faces = list(map(tuple, cap['faces']))
    c.edges = list(map(tuple, top['edges']))
    c.n = len(world)
    c.rim = tuple(top['rim'])
    c.interior = [i for i in range(c.n) if i not in c.rim]
    c.edge_id = {p: i for i, (a, b) in enumerate(c.edges) for p in ((a, b), (b, a))}
    c.edge_faces = defaultdict(list)
    for i, f in enumerate(c.faces):
        for j in range(3):
            c.edge_faces[c.edge_id[f[j], f[(j + 1) % 3]]].append(i)
    c.P = [tuple(dy(x) for x in p) for p in plan]
    c.checks = []
    c._fans()
    c.area2, grad, slopes = [], [], []
    for a, b, d in c.faces:
        ux, uy = sub(plan[b], plan[a])
        vx, vy = sub(plan[d], plan[a])
        area = ux * vy - uy * vx
        assert area > 0
        c.area2.append(rational(area.lower()))
        u, v = zeta[b] - zeta[a], zeta[d] - zeta[a]
        g = ((u * vy - v * uy) / area, (ux * v - vx * u) / area)
        grad.append(g)
        slopes.append(rational(dot(g, g).upper()))
    c.G2 = max(slopes)
    c.c, c.cD = {}, {}
    for i in c.interior:
        fan_faces, fan_edges, cyclic = c.fan[i]
        assert cyclic and len(fan_faces) == len(fan_edges)   # fan_edges[j - 1] lies between faces j - 1 and j
        keep = [j for j in range(len(fan_faces)) if frozenset(c.edges[fan_edges[j - 1]]) not in flat]
        assert len(keep) >= 3, ('fewer than three faces at vertex', i)
        g = [grad[fan_faces[j]] for j in keep]
        for j, a in enumerate(g):
            b = g[(j + 1) % len(g)]
            assert all(cross2(sub(b, a), sub(z, a)) > 0 for l, z in enumerate(g) if l not in (j, (j + 1) % len(g))), i
        area = sum(cross2(g[j], g[(j + 1) % len(g)]) for j in range(len(g))) / 2
        assert area > 0
        c.c[i] = rational(area.upper())
        c.cD[i] = dy(area)
    c.K_tot = sum(c.c.values())
    c._lengths()
    return c


def strong_failures(solid, cell, paths, leaves):
    """As check_cell of ../strong.py, for the triangulated cap: the paths whose faces do not overlap
    and the leaf clauses that are not certified. Strict convexity is asked only across the edges
    that are not flat; that the flat ones are flat is part of check_hull."""
    from durer import certify
    from hinges import Mesh, overlap
    ctx.prec = CHART_BITS
    certify.N = FAN_BITS
    cap = json.loads((PARENT / 'strong_cap/cap.json').read_text())
    topology = json.loads((PARENT / 'strong_cap/topology.json').read_text())
    assert topology['faces'] == cap['faces'] and topology['rim'] == [0, 1, 2]
    assert all(set(a) == set(b) for a, b in zip(topology['edges'], cap['edges'], strict=True))
    ids, face_ids = solid['cell_vertices'][cell], solid['cell_faces'][cell]
    assert len(set(ids)) == 43 and len(set(face_ids)) == 81 and tuple(ids[:3]) == strong.DEFAULT_RIMS[cell]
    assert {frozenset(solid['facets'][i]) for i in face_ids} == {frozenset(ids[v] for v in face) for face in cap['faces']}
    index = {v: i for i, v in enumerate(ids)}
    flat = [frozenset(index[v] for v in e) for e in solid['flat_edges'] if all(v in index for v in e)]
    local = [tuple(fmpq(q) for q in solid['points'][v]) for v in ids]
    world = [tuple(arb(q) for q in point) for point in local]
    mesh = Mesh(dict(numerators=world, outward_faces=cap['faces']), PATH_BITS)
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
    ctx.prec = CHART_BITS    # the developments set their own precision
    cert = certify.Certifier(geometry(cap, topology, world, certify, flat), FAN_EXPONENT)
    failed_fans = [i for i, row in enumerate(leaves) if not cert.leaf(row)[0]]
    return failed_paths, failed_fans


def check_cover(paths_file, leaves_file):
    """As check_cover of ../strong.py, with the clauses of this directory: the ZDD of the rim-rooted
    forests of the cap template, minus those that satisfy a clause, is empty."""
    tool = REPO / 'cpp/survivor_loop/build/survivor_loop'
    if not tool.is_file():
        sys.exit('This check requires cpp/survivor_loop/build/survivor_loop; run `make build` first.')
    cap = json.loads((PARENT / 'strong_cap/cap.json').read_text())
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
    forests = strong.forest_count(len(points), edges)
    assert forests == strong.FORESTS
    paths, leaves = strong.records(paths_file), strong.records(leaves_file)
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
            command += ['--branch-filters', str(leaves_file)]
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
    if not __debug__:
        raise SystemExit('Run without -O.')
    checks = parent_checks()
    base = flatten.Base()
    raw = gzip.decompress(SOLID.read_bytes())
    solid = json.loads(raw)
    flat = json.loads((HERE / 'flat.json').read_text())
    assert {kind: len(picks) for kind, picks in flat.items()} == FLAT
    assert flatten.serialize(base.build(flat)) == raw
    print('The solid is rebuilt exactly from the 100-vertex solid and flat.json; '
          f'SHA-256 of the decompressed solid.json.gz: {sha256(raw).hexdigest()}.', flush=True)
    triangle_edges = check_hull(solid, base, checks)
    guards = checks.check_decomposition(solid, triangle_edges)
    print('The 196 triangles form four disks with six seams and distinct guards on AB and CD, '
          'as in the 100-vertex solid; no flat edge is a seam.', flush=True)
    check_cover(HERE / 'paths.jsonl', HERE / 'leaves.jsonl')
    paths, leaves = strong.records(HERE / 'paths.jsonl'), strong.records(HERE / 'leaves.jsonl')
    for cell in strong.DEFAULT_CELLS:
        failed = strong_failures(solid, cell, paths, leaves)
        assert failed == ([], []), failed
        print(json.dumps(dict(cell=cell, paths=len(paths), fans=len(leaves), failed_paths=[], failed_fans=[],
                              path_bits=PATH_BITS, chart_bits=CHART_BITS, fan_bits=FAN_BITS,
                              fan_scale_exponent=-FAN_EXPONENT)), flush=True)
    print(f'Verified {PATHS} paths and {LEAVES} fan clauses in each of the two strong caps (triangulated, '
          'gradient polygons taken over the merged faces).', flush=True)
    weak.check_cells(solid, PARENT, guards)
    for line in recheck_weak.check(solid, json.loads((PARENT / 'weak-certificate.json').read_bytes())):
        print(line, flush=True)
    print('Verified all local conditions for the tetrahedral counting argument on the triangulated solid; '
          'an edge unfolding of the solid with 120 faces is an unfolding of the triangulated solid '
          'that cuts no flat edge.', flush=True)


if __name__ == '__main__':
    main()
