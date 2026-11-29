"""Is every vertex of the 44-vertex cap (durer.unit) needed? Remove one interior vertex at a time.

Usage:  PYTHONPATH=python python3 tools/small/unit_minimal.py [--shallow] [--jobs 8] [--out build/unit/minimal]
                [--timeout 5400] [--sets "D_r_gsj+D_r_gsk,D_r_gsj+D_r_gsk+D_r_gsm"]

For each interior vertex v, the cap without v is the convex hull of the remaining points (the
vertices stacked on v stay where they are). fo_zdd then looks for a rooted forest without overlap
in the first-order model and stops at the first one it finds. Prints one line per vertex, as the
tests finish, and keeps the lines in <out>/results.jsonl (vertices already there are skipped).
A test can take from two minutes to several hours; --timeout 0 means no limit. With --sets, the
given sets of vertices are removed instead (names joined by "+", sets separated by ",").
The progress of fo_zdd is in <out>/<names>/log.txt.
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from fractions import Fraction
from math import gcd
from durer import fo, unit, recipe

ap = argparse.ArgumentParser()
ap.add_argument("--shallow", action="store_true")
ap.add_argument("--jobs", type=int, default=8)
ap.add_argument("--timeout", type=int, default=5400)
ap.add_argument("--out", default="build/unit/minimal")
ap.add_argument("--sets", default=None)
args = ap.parse_args()
B = unit.builder(unit.SHALLOW if args.shallow else None)
os.makedirs(args.out, exist_ok=True)


def ints(values):
    den = 1
    for v in values:
        d = Fraction(v).denominator
        den = den * d // gcd(den, d)
    return [int(Fraction(v) * den) for v in values]


def run(vs):
    v = "+".join(B.names[i] for i in vs)
    keep = [i for i in range(len(B.P)) if i not in vs]
    xy = ints([c for i in keep for c in B.P[i]])
    hh = ints([B.H[i] for i in keep])
    pts = [(xy[2 * k], xy[2 * k + 1]) for k in range(len(keep))]
    work = os.path.join(args.out, v)
    os.makedirs(work, exist_ok=True)
    try:
        cap = fo.FOCap(pts, hh)
    except Exception as e:
        return v, {"error": str(e)[:100]}
    if cap.degenerate:
        return v, {"error": "degenerate hull"}
    fo.write_table(cap, os.path.join(work, "table.txt"))
    fo.write_grh(cap, os.path.join(work, "polyhedron.grh"))
    cmd = [str(recipe.FO_ZDD), "--grh", os.path.join(work, "polyhedron.grh"), "--table", os.path.join(work, "table.txt"),
           "--out-dir", work, "--batch", "8", "--per-sample", "3", "--all-valid", "1"]
    try:
        with open(os.path.join(work, "log.txt"), "w") as log:
            out = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=log, text=True,
                                 timeout=args.timeout or None).stdout
    except subprocess.TimeoutExpired:
        return v, {"timeout": args.timeout}
    res = json.loads(out)
    return v, {"vertices": cap.n, "remaining": res["remaining"], "found": res["nonoverlapping_found"]}


results = os.path.join(args.out, "results.jsonl")
done = set()
if os.path.exists(results):
    for line in open(results):
        d = json.loads(line)
        if not d.get("timeout"):
            done.add(d["removed"])
if args.sets:
    todo = [tuple(B.names.index(x) for x in part.split("+")) for part in args.sets.split(",")]
else:
    todo = [(v,) for v in range(3, len(B.P))]
todo = [vs for vs in todo if "+".join(B.names[i] for i in vs) not in done]
with ThreadPoolExecutor(args.jobs) as ex, open(results, "a") as log:
    for fut in as_completed([ex.submit(run, vs) for vs in todo]):
        v, res = fut.result()
        line = json.dumps({"removed": v, **res})
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()
