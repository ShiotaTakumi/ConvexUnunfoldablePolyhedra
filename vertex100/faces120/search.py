"""Look for the flat edges of the solid with 120 faces (not part of the argument).

A greedy search, first in a weak cap, then in a strong cap (the twin caps get the same edges).
One more edge is made flat with one more pivot vertex (flatten.py); the candidate is kept if the
solid stays convex with strictly convex faces and the local conditions still hold: in a weak cap
the saved paths of the parent directory, in a strong cap the current clauses or, if they fail,
clauses proposed again by the first-order model (python/durer/fo.py, cpp/survivor_loop fo_zdd) and
then checked on the actual coordinates. The search stops when no edge can be added.

It rewrites flat.json, paths.jsonl, leaves.jsonl and solid.json.gz of this directory (about a
quarter of an hour with 6 processes). Needs python-flint and the tools of `make build`.
"""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
import json
import math
from multiprocessing import Pool
import os
import subprocess
import sys

import verify
from verify import HERE, PARENT, REPO, flatten, strong, weak

WORK = REPO / 'build/faces120'
_BASE, _CLAUSES = None, (None, None)


def base():
    global _BASE
    if _BASE is None:
        _BASE = flatten.Base()
    return _BASE


def current_clauses(version):
    global _CLAUSES
    if _CLAUSES[0] != version:
        _CLAUSES = (version, (strong.records(WORK / f'clauses-{version}-paths.jsonl'),
                              strong.records(WORK / f'clauses-{version}-leaves.jsonl')))
    return _CLAUSES[1]


def save_clauses(version, clauses):
    WORK.mkdir(parents=True, exist_ok=True)
    for name, rows in zip(('paths', 'leaves'), clauses):
        (WORK / f'clauses-{version}-{name}.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in rows))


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


def trial(kind, flat, version, tag, with_weak=False):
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
        if kind == 'weak' or with_weak:
            if not weak_holds(solid):
                return 'weak paths', None
            if kind == 'weak':
                return 'ok', None
        if verify.strong_failures(solid, 0, *current_clauses(version)) == ([], []):
            return 'ok', None
        new = first_order_clauses(solid, tag)
        if new is None:
            return 'forests survive at first order', None
        return ('ok', new) if verify.strong_failures(solid, 0, *new) == ([], []) else ('clauses', None)
    except (AssertionError, ValueError) as error:
        return 'refused: ' + repr(error)[:80], None


def worker(job):
    kind, flat, version, pick = job
    extended = dict(flat, **{kind: flat[kind] + [pick]})
    return pick, trial(kind, extended, version, f'search-{os.getpid()}')[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--procs', type=int, default=6)
    procs = parser.parse_args().procs
    b = base()
    flat = {'strong': [], 'weak': []}
    version = 0
    clauses = (strong.records(PARENT / 'strong_cap/paths.jsonl'), strong.records(PARENT / 'strong_cap/leaves.jsonl'))
    save_clauses(version, clauses)
    with Pool(procs) as pool:
        for kind, cell in (('weak', 2), ('strong', 0)):
            local = {v: i for i, v in enumerate(b.ids[cell])}
            quad = {tuple(sorted((local[e[0]], local[e[1]]))): {local[v] for v in (*e, c, d)}
                    for e, (f, g, c, d) in b.inner[cell].items()}
            for round_ in range(1, 100):
                done = {tuple(e) for e, _ in flat[kind]}
                used = {p for _, p in flat[kind]}
                # a pivot must occur in the new equation or in an old one, or the system is singular
                touched = set().union(*(quad[e] for e in done)) if done else set()
                jobs = [(kind, flat, version, [list(e), p]) for e in sorted(quad) if e not in done
                        for p in sorted((quad[e] | touched) - used - {0, 1, 2})]
                results = pool.map(worker, jobs, chunksize=1)
                tally = Counter(status.split(':')[0] for _, status in results)
                print(f'{kind} cap {cell}, round {round_}: {len(flat[kind])} flat edges, {len(jobs)} trials',
                      dict(tally), flush=True)
                added = 0
                for pick, status in results:
                    if (status != 'ok' or tuple(pick[0]) in {tuple(e) for e, _ in flat[kind]}
                            or pick[1] in {p for _, p in flat[kind]}):
                        continue
                    extended = dict(flat, **{kind: flat[kind] + [pick]})
                    status, new = trial(kind, extended, version, 'search-main', with_weak=True)
                    if status == 'ok':
                        flat, added = extended, added + 1
                        if new is not None:
                            version, clauses = version + 1, new
                            save_clauses(version, clauses)
                        print('  flat:', pick, flush=True)
                if not added:
                    break
    (HERE / 'flat.json').write_text(json.dumps(flat) + '\n')
    for name, rows in zip(('paths.jsonl', 'leaves.jsonl'), clauses):
        (HERE / name).write_text(''.join(json.dumps(row) + '\n' for row in rows))
    solid = b.build(flat)
    (HERE / 'solid.json.gz').write_bytes(gzip.compress(flatten.serialize(solid), mtime=0))
    print(f"{len(solid['flat_edges'])} flat edges, {len(solid['polygons'])} faces",
          dict(sorted(Counter(map(len, solid['polygons'])).items())))


if __name__ == '__main__':
    main()
