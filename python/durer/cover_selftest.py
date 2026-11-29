"""Independent spot check of the cover: forests that survive the seeds must satisfy a leaf.

Usage:
  PYTHONPATH=python python3 -m durer.cover_selftest output/proof/cover_samples/samples.jsonl
        [--out output/proof/cover_selftest.json]

The samples are rooted forests drawn uniformly from the ZDD after the seeds were removed
(survivor_loop --dump-samples). durer.cover says that the leaves remove all of them. Here every
sample is examined directly in Python, without the ZDD filter code:
  * it is a rooted forest (a spanning tree of the graph containing the rim edges 0-1 and 0-2, and
    not the rim edge 1-2);
  * it satisfies no seed (some crossed edge of every seed path is cut);
  * it satisfies at least one leaf: the parent edge of v is not in X, and each tracked vertex hangs
    from v through an edge of X exactly when its pattern entry is 1.
This is a statistical check, not part of the proof.
"""

import argparse
import json
from pathlib import Path

from . import source

PROOF = source.REPO / "output" / "proof"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("samples")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    tj = json.loads((source.REPO / "data" / "template" / "template.json").read_text())
    edges = [tuple(e["vertices"]) for e in tj["edges"]]
    rim = set(tj["rim"])
    n = len(tj["vertices"])
    rim_edges = {i for i, (a, b) in enumerate(edges) if a in rim and b in rim}
    e12 = [i for i in rim_edges if set(edges[i]) == {1, 2}][0]
    seeds = [frozenset(json.loads(l)["edges"]) for l in (PROOF / "seeds.jsonl").read_text().splitlines() if l.strip()]
    leaves = [json.loads(l) for l in (PROOF / "leaves.jsonl").read_text().splitlines() if l.strip()]
    for L in leaves:
        L["Xs"] = frozenset(L["X"])
    by_v = {}
    for L in leaves:
        by_v.setdefault(L["v"], []).append(L)

    samples = [frozenset(json.loads(l)["cut_edges"]) for l in Path(args.samples).read_text().splitlines() if l.strip()]
    res = {"samples": len(samples), "rooted_forest": 0, "satisfies_no_seed": 0, "satisfies_a_leaf": 0,
           "distinct_samples": len(set(samples))}
    uncovered = []
    for cut in samples:
        # rooted forest: interior cut edges form a forest in which every vertex reaches exactly one rim vertex
        interior_cut = [e for e in cut if e not in rim_edges]
        adj = {u: [] for u in range(n)}
        for e in interior_cut:
            a, b = edges[e]
            adj[a].append((e, b))
            adj[b].append((e, a))
        parent_edge, parent, seen = {}, {}, set(rim)
        queue = list(rim)
        tree = True
        for u in queue:
            for e, x in adj[u]:
                if e == parent_edge.get(u):
                    continue
                if x in seen:
                    tree = False
                    continue
                seen.add(x)
                parent_edge[x], parent[x] = e, u
                queue.append(x)
        ok_forest = (tree and len(seen) == n and len(interior_cut) == n - 3
                     and (cut & rim_edges) == (rim_edges - {e12}))
        res["rooted_forest"] += ok_forest
        res["satisfies_no_seed"] += all(s & cut for s in seeds)
        # hang[v][u] = the edge at v through which u hangs from v (for every ancestor v of u)
        hang = {v: {} for v in range(n)}
        for u in range(n):
            x = u
            while x in parent:
                hang[parent[x]][u] = parent_edge[x]
                x = parent[x]
        found = False
        for v, group in by_v.items():
            pe = parent_edge.get(v)
            hv = hang[v]
            for L in group:
                X = L["Xs"]
                if pe in X:
                    continue
                if all((hv.get(u) in X) == bool(p) for u, p in zip(L["tracked"], L["pattern"])):
                    found = True
                    break
            if found:
                break
        res["satisfies_a_leaf"] += found
        if not found and len(uncovered) < 5:
            uncovered.append(sorted(cut))
    res["uncovered_examples"] = uncovered
    res["pass"] = (res["rooted_forest"] == res["satisfies_no_seed"] == res["satisfies_a_leaf"] == len(samples))
    print(json.dumps(res, indent=1))
    if args.out:
        Path(args.out).write_text(json.dumps(res, indent=1) + "\n")
    if not res["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
