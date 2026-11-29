"""Remove vertices from the 44-vertex cap (durer.unit) and look for a forest without overlap near a
known one: the parents of most vertices are fixed, the others are tried in every way.

Usage:  PYTHONPATH=python python3 tools/small/unit_local.py --remove D_r_gsm --base build/unit/minimal/D_r_gPm
                --free D_r_ [--limit 5] [--out FILE]

  --remove  names joined by "+": the cap is the convex hull of the remaining points
  --base    a directory written by unit_minimal.py (its name says what was removed there) with a
            forest in nonoverlapping.jsonl; the parents of that forest are kept
  --free    prefixes (comma separated) of the vertices whose parent is free; a vertex whose parent
            in the base forest is gone, or is no longer a neighbour, is free as well

The search is exhaustive over the free parents and exact (the first-order test of durer.fo, in
integers). A forest found here settles the question for this removal: the smaller cap has a rooted
forest without overlap in the first-order model. Finding none says nothing.
"""
import argparse, json, sys, time
from fractions import Fraction
from math import gcd
from durer import fo, unit

ap = argparse.ArgumentParser()
ap.add_argument("--remove", required=True)
ap.add_argument("--base", required=True)
ap.add_argument("--base-line", type=int, default=0)
ap.add_argument("--free", default="")
ap.add_argument("--limit", type=int, default=5)
ap.add_argument("--node-limit", type=int, default=None)
ap.add_argument("--shallow", action="store_true")
ap.add_argument("--out", default=None)
args = ap.parse_args()


def ints(values):
    den = 1
    for v in values:
        d = Fraction(v).denominator
        den = den * d // gcd(den, d)
    return [int(Fraction(v) * den) for v in values]


B = unit.builder(unit.SHALLOW if args.shallow else None)
removed = args.remove.split("+")
keep = [i for i in range(len(B.P)) if B.names[i] not in removed]
names = [B.names[i] for i in keep]
xy = ints([c for i in keep for c in B.P[i]])
hh = ints([B.H[i] for i in keep])
cap = fo.FOCap([(xy[2 * k], xy[2 * k + 1]) for k in range(len(keep))], hh)
n, nbrs, c, P = cap.n, cap.nbrs, cap.c, cap.P

base_removed = args.base.rstrip("/").split("/")[-1].split("+")
bnames = [x for x in B.names if x not in base_removed]
bpar = json.loads(open(args.base + "/nonoverlapping.jsonl").read().splitlines()[args.base_line])["parent"]
par0 = {x: bnames[bpar[bnames.index(x)]] for x in bnames[3:]}
prefixes = [p for p in args.free.split(",") if p]
allowed = [None] * n
free = []
for v in range(3, n):
    x = names[v]
    q = par0.get(x)
    if any(x.startswith(p) for p in prefixes) or q not in names or names.index(q) not in nbrs[v]:
        allowed[v] = set(nbrs[v])
        free.append(x)
    else:
        allowed[v] = {names.index(q)}
print("removed:", args.remove, " base:", args.base)
print("kept from the base:", " ".join(f"{x}->{par0[x]}" for x in names[3:] if x in unit.FRAME_NAMES and x not in free))
print("free:", " ".join(f"{x}({len(allowed[names.index(x)])})" for x in free), flush=True)

parent = [-1, -1, -1] + [None] * (n - 3)
closed = [False] * n
children = [[] for _ in range(n)]
sub = [None] * n
stack = [("pre", 2), ("pre", 1), ("pre", 0)]
found = []
state = {"nodes": 0, "stopped": False}


def reachable():
    seen = [False] * n
    todo = [v for v in range(n) if parent[v] is not None and not closed[v]]
    for v in todo:
        seen[v] = True
    while todo:
        v = todo.pop()
        for u in nbrs[v]:
            if parent[u] is None and not seen[u] and v in allowed[u]:
                seen[u] = True
                todo.append(u)
    return all(seen[u] for u in range(n) if parent[u] is None)


def rec():
    if state["stopped"]:
        return
    state["nodes"] += 1
    if args.node_limit and state["nodes"] > args.node_limit:
        state["stopped"] = True
        return
    if not stack:
        found.append(list(parent))
        print("without overlap:", " ".join(f"{x}->{names[parent[names.index(x)]]}" for x in free), flush=True)
        if len(found) >= args.limit:
            state["stopped"] = True
        return
    kind, v = stack.pop()
    if kind == "post":
        D, Mx, My = (c[v], c[v] * P[v][0], c[v] * P[v][1]) if v >= 3 else (0, 0, 0)
        for u in children[v]:
            D, Mx, My = D + sub[u][0], Mx + sub[u][1], My + sub[u][2]
        sub[v] = (D, Mx, My)
        if not cap.overlap_at(v, parent[v], children[v], sub):
            rec()
        stack.append((kind, v))
        return
    cand = [u for u in nbrs[v] if parent[u] is None and v in allowed[u]]
    must = [u for u in cand if len(allowed[u]) == 1]
    opt = [u for u in cand if len(allowed[u]) > 1]
    closed[v] = True
    for mask in range(1 << len(opt)):
        C = [u for u in cand if u in must or mask >> opt.index(u) & 1]
        for u in C:
            parent[u] = v
        children[v] = C
        if reachable():
            size = len(stack)
            stack.append(("post", v))
            for u in reversed(C):
                stack.append(("pre", u))
            rec()
            del stack[size:]
        for u in C:
            parent[u] = None
        if state["stopped"]:
            break
    children[v] = []
    closed[v] = False
    stack.append((kind, v))


sys.setrecursionlimit(100000)
t0 = time.time()
rec()
for par in found:
    assert not cap.forest_overlaps(par)
res = {"removed": args.remove, "base": args.base, "free": free, "found": len(found), "nodes": state["nodes"],
       "exhausted": not state["stopped"],
       "forests": [{names[v]: names[par[v]] for v in range(3, n)} for par in found]}
print(f"forests without overlap: {len(found)}" + ("" if state["stopped"] else " (all of them)") +
      f", {state['nodes']} search nodes, {time.time() - t0:.1f} s")
if args.out:
    with open(args.out, "a") as f:
        f.write(json.dumps(res) + "\n")
