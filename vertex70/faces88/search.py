"""Look for the flat edges of the solid with 88 faces (not part of the argument).

A greedy search, first in a weak cap, then in a strong cap (the twin caps get the same edges).
One more edge is made flat with one more pivot vertex (flatten.py); the candidate is kept if the
solid stays convex with strictly convex faces and the local conditions still hold: in a weak cap
the saved paths of the parent directory, in a strong cap the current clauses or, if they fail,
clauses proposed again by the first-order model (python/durer/fo.py, cpp/survivor_loop fo_zdd) and
then checked on the actual coordinates. The candidates (an edge and a pivot) are tried in a random
order, given by --seed; passes are repeated until no edge can be added.

The files of this directory are the result of --seed 1 (17 flat edges in a strong cap, 7 in a weak
cap). The seeds 2 to 6 gave 16, 17, 17, 17, 17 and 7; trying the candidates in sorted order gave 16
and 7 (90 faces).

It rewrites flat.json, paths.jsonl, leaves.jsonl and solid.json.gz of this directory (about ten
minutes, one process). Needs python-flint and the tools of `make build`.
"""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
import json
import math
import random
import subprocess

import verify
from verify import HERE, PARENT, REPO, flatten, strong, weak

WORK = REPO / 'build/faces88'
_BASE = None


def base():
    global _BASE
    if _BASE is None:
        _BASE = flatten.Base()
    return _BASE


def weak_holds(solid):
    """The saved paths of the two weak caps (the first of the two checks of the parent directory)."""
    geometry, families, reorder = weak.load(PARENT)
    evidence = json.loads((PARENT / 'weak-certificate.json').read_bytes())
    for (cell, _, _, trees), saved in zip(weak.CASES, evidence['cells'], strict=True):
        points, faces, _ = weak.get_cap(solid, cell)
        result = weak.test_cap(points, faces, saved['proof_paths'], geometry, families, reorder, weak.BITS)
        if result['trees'] != trees or result['failed_seed_paths'] or result['uncovered_trees']:
            return False
    return True


def first_order_clauses(solid, tag):
    """Clauses for strong cap 0 from the first-order model. The model only proposes clauses; flat
    edges are allowed in it (the curvature of every vertex is still positive)."""
    from durer import fo

    class FlatCap(fo.FOCap):
        def _curvature(self):
            c = [Fraction(0)] * self.n
            for v in range(3, self.n):
                ring = self.nbrs[v]
                d = len(ring)
                g = [self._gradient(v, ring[i], ring[(i + 1) % d]) for i in range(d)]
                twice = sum(g[i][0] * g[(i + 1) % d][1] - g[i][1] * g[(i + 1) % d][0] for i in range(d))
                if twice == 0:
                    raise ValueError(f'no curvature at vertex {v}')
                c[v] = abs(twice) / 2
            self.c_exact = c
            den = math.lcm(*[x.denominator for x in c])
            ints = [int(x * den) for x in c]
            self.c = [x // math.gcd(*ints) for x in ints]

    cap = json.loads((PARENT / 'strong_cap/cap.json').read_text())
    pts = [tuple(Fraction(c) for c in solid['points'][v]) for v in solid['cell_vertices'][0]]
    assert all(p[2] == 0 for p in pts[:3])
    den = math.lcm(*[c.denominator for p in pts for c in p[:2]])
    hden = math.lcm(*[p[2].denominator for p in pts])
    focap = FlatCap([(int(p[0]*den), int(p[1]*den)) for p in pts], [int(p[2]*hden) for p in pts],
                    faces=[tuple(f) for f in cap['faces']], edges=[tuple(e) for e in cap['edges']])
    work = WORK / tag
    work.mkdir(parents=True, exist_ok=True)
    fo.write_table(focap, work / 'table.txt')
    fo.write_grh(focap, work / 'polyhedron.grh')
    out = subprocess.run([str(REPO / 'cpp/survivor_loop/build/fo_zdd'), '--grh', str(work / 'polyhedron.grh'),
                          '--table', str(work / 'table.txt'), '--out-dir', str(work), '--batch', '8',
                          '--per-sample', '3', '--quiet'], check=True, stdout=subprocess.PIPE, text=True).stdout
    if json.loads(out)['remaining'] != '0':
        return None
    return strong.records(work / 'paths.jsonl'), strong.records(work / 'clauses.jsonl')


def trial(kind, flat, clauses, tag):
    """Test the solid of `flat`. Returns (status, new clauses or None)."""
    b = base()
    cell = dict(flatten.KINDS)[kind]
    quick = b.flatten(b.points, cell, flat[kind])
    if quick is None or not b.locally_convex(quick, cell, flat[kind]):
        return 'geometry', None
    solid = b.build(flat)
    if solid is None:
        return 'geometry', None
    try:
        if not weak_holds(solid):
            return 'weak paths', None
        if kind == 'weak':
            return 'ok', None
        if verify.strong_failures(solid, 0, *clauses) == ([], []):
            return 'ok', None
        new = first_order_clauses(solid, tag)
        if new is None:
            return 'forests survive at first order', None
        return ('ok', new) if verify.strong_failures(solid, 0, *new) == ([], []) else ('clauses', None)
    except (AssertionError, ValueError) as error:
        return 'refused: ' + repr(error)[:80], None


def candidates(kind, flat):
    """The picks [edge, pivot] (local numbers) that can be added: a new edge, and an unused interior
    vertex that occurs in the new equation or in an old one (otherwise the system is singular)."""
    b = base()
    cell = dict(flatten.KINDS)[kind]
    local = {v: i for i, v in enumerate(b.ids[cell])}
    quad = {tuple(sorted((local[e[0]], local[e[1]]))): {local[v] for v in (*e, c, d)}
            for e, (f, g, c, d) in b.inner[cell].items()}
    done = {tuple(e) for e, _ in flat[kind]}
    used = {p for _, p in flat[kind]}
    touched = set().union(*(quad[e] for e in done)) if done else set()
    return [[list(e), p] for e in sorted(quad) if e not in done for p in sorted((quad[e] | touched) - used - {0, 1, 2})]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--seed', type=int, default=1)
    seed = parser.parse_args().seed
    rng = random.Random(seed)
    flat = {'strong': [], 'weak': []}
    clauses = (strong.records(PARENT / 'strong_cap/paths.jsonl'), strong.records(PARENT / 'strong_cap/leaves.jsonl'))
    for kind in ('weak', 'strong'):
        while True:
            picks = candidates(kind, flat)
            rng.shuffle(picks)
            added, tally = 0, Counter()
            for pick in picks:
                if tuple(pick[0]) in {tuple(e) for e, _ in flat[kind]} or pick[1] in {p for _, p in flat[kind]}:
                    continue
                extended = dict(flat, **{kind: flat[kind] + [pick]})
                status, new = trial(kind, extended, clauses, f'search-{seed}')
                tally[status.split(':')[0]] += 1
                if status == 'ok':
                    flat, added = extended, added + 1
                    if new is not None:
                        clauses = new
            print(f'{kind} cap: {len(flat[kind])} flat edges after a pass of {len(picks)} candidates', dict(tally), flush=True)
            if not added:
                break
    (HERE / 'flat.json').write_text(json.dumps(flat) + '\n')
    for name, rows in zip(('paths.jsonl', 'leaves.jsonl'), clauses):
        (HERE / name).write_text(''.join(json.dumps(row) + '\n' for row in rows))
    solid = base().build(flat)
    (HERE / 'solid.json.gz').write_bytes(gzip.compress(flatten.serialize(solid), mtime=0))
    print(f"{len(solid['flat_edges'])} flat edges, {len(solid['polygons'])} faces",
          dict(sorted(Counter(map(len, solid['polygons'])).items())))


if __name__ == '__main__':
    main()
