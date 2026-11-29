"""Count the cut forests of the template rooted on the rim, exactly, in two independent ways.

Usage:  PYTHONPATH=python python3 -m durer.count_trees [--out output/template/spanning_trees.json]

1. Matrix-tree theorem: the determinant of the Laplacian of the template graph restricted to the
   68 interior vertices (the rim is grounded, i.e. contracted to one point). Exact integer
   determinant by fraction-free Gaussian elimination (Bareiss).
2. The ZDD of CountingNonoverlappingUnfoldings (Phase 4 binary, run read-only from its build
   directory) on polyhedron.grh with forced_rim.jsonl (spanning trees containing rim edges 0-1 and
   0-2).
"""

import argparse
import json
import subprocess
from pathlib import Path

from . import source, zdd
from .template import RIM, load


def bareiss_det(M):
    M = [row[:] for row in M]
    n = len(M)
    sign = 1
    prev = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            for i in range(k + 1, n):
                if M[i][k] != 0:
                    M[k], M[i] = M[i], M[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def matrix_tree_count(t):
    interior = t.interior_vertices()
    idx = {v: i for i, v in enumerate(interior)}
    n = len(interior)
    L = [[0] * n for _ in range(n)]
    for u, v in t.edges:
        for a, b in ((u, v), (v, u)):
            if a in idx:
                L[idx[a]][idx[a]] += 1
                if b in idx:
                    L[idx[a]][idx[b]] -= 1
    return bareiss_det(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    t = load("lean")
    n1 = matrix_tree_count(t)
    print(f"matrix-tree theorem (rim contracted): {n1}")

    data_dir = source.REPO / "data" / "template"
    res = zdd.run(data_dir / "polyhedron.grh", data_dir / "forced_rim.jsonl")
    n2 = int(res["non_overlapping_count"])
    print(f"ZDD (rim edges 0-1, 0-2 forced):       {n2}")
    print(f"ZDD all spanning trees of G (no rim forcing): {res['spanning_tree_count']}")
    if n1 != n2:
        print("FAIL  the two counts differ")
        raise SystemExit(1)
    print(f"PASS  both give {n1} (about 10^{len(str(n1)) - 1})")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps({
            "rooted_forests": str(n1),
            "method_1": "matrix-tree theorem, exact integer determinant",
            "method_2": "ZDD (CountingNonoverlappingUnfoldings spanning_tree_zdd), rim edges forced",
            "spanning_trees_of_template_graph": res["spanning_tree_count"],
            "exact": True,
        }, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
