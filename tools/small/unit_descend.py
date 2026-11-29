"""Make the exponents of the 44-vertex cap (durer.unit) coarser, one at a time, keeping the property.

Usage:  PYTHONPATH=python python3 tools/small/unit_descend.py [--out build/unit/descend] [--passes 3]

Greedy descent: for each exponent in turn, lower it by 4, 2 or 1 as long as fo_zdd still leaves no
rooted forest in the first-order model (exact rationals, about 15 seconds per test). The state is
written to <out>/state.json after every accepted step.
"""
import argparse, json, os
from durer import unit

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="build/unit/descend")
ap.add_argument("--passes", type=int, default=3)
ap.add_argument("--timeout", type=int, default=150)
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
state_file = os.path.join(args.out, "state.json")
p = dict(unit.DEFAULTS)
if os.path.exists(state_file):
    p.update(json.load(open(state_file)))
ORDER = ["dj", "bf", "f", "eta", "zeta", "a", "sf", "b", "tilt"]
FLOOR = {"dj": 2, "bf": 2, "f": 3, "eta": 2, "zeta": 1, "a": 6, "sf": 3, "b": 3, "tilt": 1}


def ok(q):
    try:
        B, res = unit.build(os.path.join(args.out, "work"), q, timeout=args.timeout)
    except ValueError as e:                      # a part does not fit its face any more
        return False, {"error": str(e)[:80]}
    return res.get("remaining") == "0", res


for it in range(args.passes):
    changed = False
    for key in ORDER:
        for step in (4, 2, 1):
            while p[key] - step >= FLOOR[key]:
                q = dict(p, **{key: p[key] - step})
                good, res = ok(q)
                print(json.dumps({"try": {key: q[key]}, "ok": good, "remaining": res.get("remaining"),
                                  "error": res.get("error"), "dmin": res.get("log2_min_distance")}), flush=True)
                if not good:
                    break
                p = q
                changed = True
                json.dump(p, open(state_file, "w"))
    print(json.dumps({"pass": it + 1, "state": p}), flush=True)
    if not changed:
        break
