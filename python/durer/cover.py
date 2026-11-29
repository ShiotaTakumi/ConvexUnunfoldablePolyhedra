"""The exact cover: the clauses of output/proof/ leave no rooted forest.

Usage:  PYTHONPATH=python python3 -m durer.cover [--out output/proof/cover.json]
                [--leaves FILE --seeds FILE --work DIR]     (another set of clauses)
                [--cap DIR --cells DIR]                      (another cap and its four cells)

The ZDD of the rooted forests of the template graph (spanning trees containing the rim edges 0-1
and 0-2) is built, and every forest that satisfies a clause is removed:
  seeds.jsonl   a forest in which all the edges crossed by the path are glued;
  leaves.jsonl  a forest in which the parent edge of v is not in X and each tracked vertex hangs
                from v through X exactly when its pattern entry is 1.
The count of what is left is exact integer arithmetic (TdZdd). The graph polyhedron.grh is the
same file for the template and for the four cells (checked here), so one run covers all of them.
The files are identified by their SHA-256, which the certificates of durer.certify also record.
"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from . import source

PROOF = source.REPO / "output" / "proof"
DATA = source.REPO / "data"
BIN = source.REPO / "cpp" / "survivor_loop" / "build" / "survivor_loop"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def seed_edge_sets(seeds_file):
    sets = set()
    for line in Path(seeds_file).read_text().splitlines():
        if line.strip():
            sets.add(tuple(sorted(set(json.loads(line)["edges"]))))
    return sorted(sets, key=lambda e: (len(e), e))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(PROOF / "cover.json"))
    ap.add_argument("--leaves", default=str(PROOF / "leaves.jsonl"))
    ap.add_argument("--seeds", default=str(PROOF / "seeds.jsonl"))
    ap.add_argument("--work", default=str(PROOF / "cover"))
    ap.add_argument("--cap", default=None, help="directory of the cap (template.json, mesh.txt, polyhedron.grh, "
                                                "forced_rim.jsonl); default data/template")
    ap.add_argument("--cells", default=None, help="directory holding cell0 .. cell3; default data/cells")
    args = ap.parse_args(argv)
    leaves, seeds_file = Path(args.leaves), Path(args.seeds)
    cap_dir = Path(args.cap) if args.cap else DATA / "template"
    cells_dir = Path(args.cells) if args.cells else DATA / "cells"

    grh = cap_dir / "polyhedron.grh"
    same = all((cells_dir / f"cell{k}" / "polyhedron.grh").read_bytes() == grh.read_bytes() for k in range(4))
    if not same:
        raise SystemExit("FAIL  the cells do not all have the template's polyhedron.grh")
    grh_edges = [tuple(int(x) for x in line.split()) for line in grh.read_text().splitlines() if line.strip()]
    # The edge ids of the clauses are those of each cell's template.json; they must be the lines of
    # the graph given to the ZDD, with the rim edges first.
    cell_hashes = {}
    for k in range(4):
        tj = cells_dir / f"cell{k}" / "template.json"
        d = json.loads(tj.read_text())
        if [tuple(e["vertices"]) for e in d["edges"]] != grh_edges or d["rim"] != [0, 1, 2]:
            raise SystemExit(f"FAIL  cell {k}: the edges of template.json are not the lines of polyhedron.grh")
        cell_hashes[f"cell{k}"] = sha(tj)
    if grh_edges[:3] != [(0, 1), (1, 2), (0, 2)]:
        raise SystemExit("FAIL  the rim edges are not the first three edges")
    forced = (cap_dir / "forced_rim.jsonl").read_text()
    if [json.loads(l)["edges"] for l in forced.splitlines()] != [[0], [2]]:
        raise SystemExit("FAIL  forced_rim.jsonl does not force the rim edges 0-1 and 0-2")
    n_vertices = 1 + max(max(e) for e in grh_edges)
    for line in leaves.read_text().splitlines():
        if line.strip() and not (3 <= json.loads(line)["v"] < n_vertices):
            raise SystemExit("FAIL  a leaf at a rim vertex")
    # the number of rooted forests, computed here by the matrix-tree theorem (durer.count_trees and
    # `make check` compare it with the ZDD count)
    from .count_trees import matrix_tree_count
    from .template import load, load_json
    rooted = str(matrix_tree_count(load_json(cap_dir / "template.json") if args.cap else load("lean")))
    sets = seed_edge_sets(seeds_file)
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    edge_sets = work / "edge_sets_in.jsonl"
    edge_sets.write_text(forced + "".join(json.dumps({"edges": list(e)}) + "\n" for e in sets))
    n_leaves = sum(1 for line in leaves.read_text().splitlines() if line.strip())
    cmd = [str(BIN), "--mesh", str(cap_dir / "mesh.txt"), "--grh", str(grh),
           "--edge-sets", str(edge_sets), "--branch-filters", str(leaves), "--rounds", "0",
           "--squeeze-log2", "128", "--prec", "1280", "--out-dir", str(work)]
    with open(work / "progress.txt", "w") as err:
        subprocess.run(cmd, check=True, stderr=err)
    summary = json.loads((work / "summary.json").read_text())
    out = {
        "graph": ("data/template/polyhedron.grh" if not args.cap else str(grh)) + " (identical for cells 0-3)",
        "graph_sha256": sha(grh),
        "seeds_sha256": sha(seeds_file), "leaves_sha256": sha(leaves),
        "seed_edge_sets": len(sets), "leaves": n_leaves,
        "edge_set_lines_applied": summary["initial_lines"],
        "branch_filters_applied": summary["branch_filters_applied"],
        "rooted_forests": rooted,
        "remaining": summary["remaining"],
        "cell_template_sha256": cell_hashes,
        "checked": ["the four cells and the template have the same polyhedron.grh",
                    "the edges of each cell's template.json are the lines of polyhedron.grh, rim edges first",
                    "forced_rim.jsonl forces the rim edges 0-1 and 0-2", "every leaf is at an interior vertex"],
    }
    ok = (summary["remaining"] == "0" and summary["initial_lines"] == len(sets) + 2
          and summary["branch_filters_applied"] == n_leaves)
    out["covered"] = ok
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
