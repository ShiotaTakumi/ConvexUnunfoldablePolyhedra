"""The record of the removal test of the 44-vertex cap (durer.unit): for each set of removed
vertices, a rooted forest of the smaller cap without overlap in the first-order model.

Usage:  PYTHONPATH=python python3 tools/small/unit_removal.py check   [--file output/small/unit/removal.json]
        PYTHONPATH=python python3 tools/small/unit_removal.py collect [--file ...] [--minimal build/unit/minimal]
                                                                      [--local build/unit/local]

`collect` gathers the forests found by unit_minimal.py (fo_zdd, signs with MPFR) and by
unit_local.py (exact local search) into one file. `check` rebuilds each smaller cap (the convex
hull of the remaining points, exact rationals) and tests each recorded forest with the exact
first-order test of durer.fo (integers): it must be a rooted spanning forest without overlap.
A few seconds per forest (about three minutes in all).
"""
import argparse, glob, json, os, sys
from fractions import Fraction
from math import gcd
from durer import fo, unit

ap = argparse.ArgumentParser()
ap.add_argument("command", choices=["check", "collect"])
ap.add_argument("--file", default="output/small/unit/removal.json")
ap.add_argument("--minimal", default="build/unit/minimal")
ap.add_argument("--local", default="build/unit/local")
args = ap.parse_args()
B = unit.builder()


def ints(values):
    den = 1
    for v in values:
        d = Fraction(v).denominator
        den = den * d // gcd(den, d)
    return [int(Fraction(v) * den) for v in values]


def smaller_cap(removed):
    keep = [i for i in range(len(B.P)) if B.names[i] not in removed]
    xy = ints([c for i in keep for c in B.P[i]])
    hh = ints([B.H[i] for i in keep])
    return [B.names[i] for i in keep], fo.FOCap([(xy[2 * k], xy[2 * k + 1]) for k in range(len(keep))], hh)


if args.command == "collect":
    rows = {}
    for path in sorted(glob.glob(os.path.join(args.minimal, "*", "nonoverlapping.jsonl"))):
        key = os.path.basename(os.path.dirname(path))
        key = key[:-5] if key.endswith("_long") else key
        lines = open(path).read().splitlines()
        if not lines or key in rows:
            continue
        names = [x for x in B.names if x not in key.split("+")]
        par = json.loads(lines[0])["parent"]
        rows[key] = {"removed": key.split("+"), "found_by": "fo_zdd",
                     "parent": {names[v]: names[par[v]] for v in range(3, len(names))}}
    for path in sorted(glob.glob(os.path.join(args.local, "*.jsonl"))):
        for line in open(path):
            d = json.loads(line)
            if d["found"] and d["removed"] not in rows:
                rows[d["removed"]] = {"removed": d["removed"].split("+"), "found_by": "local search",
                                      "parent": d["forests"][0]}
    order = {x: i for i, x in enumerate(B.names)}
    out = sorted(rows.values(), key=lambda r: (len(r["removed"]), [order[x] for x in r["removed"]]))
    with open(args.file, "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(r) for r in out) + "\n]\n")
    singles = {r["removed"][0] for r in out if len(r["removed"]) == 1}
    print(f"{len(out)} removals written to {args.file}; single vertices: {len(singles)} of {len(B.names) - 3}")
    missing = [x for x in B.names[3:] if x not in singles]
    if missing:
        print("no forest recorded for the removal of:", " ".join(missing))
    sys.exit(0)

rows = json.load(open(args.file))
bad = 0
for r in rows:
    names, cap = smaller_cap(r["removed"])
    if cap.degenerate:
        print("FAIL  degenerate hull without", "+".join(r["removed"]))
        bad += 1
        continue
    parent = [-1, -1, -1] + [names.index(r["parent"][x]) for x in names[3:]]
    adjacent = all(parent[v] in cap.nbrs[v] for v in range(3, cap.n))
    try:
        ok = adjacent and not cap.forest_overlaps(parent)
    except ValueError:
        ok = False
    bad += not ok
    print(("PASS" if ok else "FAIL") + f"  without {'+'.join(r['removed'])}: {cap.n} vertices, the recorded forest "
          f"is a rooted forest without first-order overlap ({r['found_by']})", flush=True)
singles = {r["removed"][0] for r in rows if len(r["removed"]) == 1}
missing = [x for x in B.names[3:] if x not in singles]
print(f"single vertices covered: {len(singles)} of {len(B.names) - 3}" + (f" (not covered: {' '.join(missing)})" if missing else ""))
print(f"{len(rows) - bad} PASS, {bad} FAIL")
sys.exit(1 if bad else 0)
