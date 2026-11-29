"""Exhaustive test of the whole method on a small cap (the first rows of the template).

Usage:  PYTHONPATH=python python3 -m durer.smalltest [--rows 10] [--out output/proof/smalltest_n10.json]

The cap made of the first `rows` rows of the template (a stacked triangulation, checked to be
strictly convex) is small enough to list all its rooted forests. The test runs every tool on it
and compares with brute force:

 1. the number of rooted forests listed from the ZDD equals the matrix-tree count;
 2. BranchFilter (C++): for random filters, the forests kept / removed are exactly those for which
    the condition holds when computed directly from each forest (survivor_loop --selftest-branch);
 3. every forest is unfolded with python decimal at s = 2^-K and classified as overlapping or not
    (all pairs of faces);
 4. complete search: with all minimal overlapping paths (mope_search without a length limit), the
    forests left by the ZDD are exactly the nonoverlapping ones;
 5. soundness of the certified clauses: the seeds and the heavy-vertex leaves accepted by
    durer.certify (for all 0 < s <= 2^-K0) remove only forests that overlap in the brute force.

A small cap generally has nonoverlapping forests, so 5 is a real test: a wrong clause would remove
one of them.
"""

import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
from decimal import getcontext
from pathlib import Path

from . import certify, export_template, source
from .count_trees import matrix_tree_count
from .template import load, load_json, make_variant
from .verify_forest import check_combinatorics, classify, unfold_tree
from .verify_paths import Unfolder

MOPE = source.REPO / "cpp" / "mope_search" / "build" / "mope_search"
LOOP = source.REPO / "cpp" / "survivor_loop" / "build" / "survivor_loop"


def run(cmd, stdout=None):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(source.REPO / "python")
    return subprocess.run([str(c) for c in cmd], check=True, env=env, cwd=source.REPO,
                          stdout=stdout, stderr=subprocess.DEVNULL, text=True)


def read_cuts(path):
    return [frozenset(json.loads(l)["cut_edges"]) for l in Path(path).read_text().splitlines() if l.strip()]


def forest_overlaps(t, unf, cut, tol_exp):
    """'yes' / 'no' / 'unsure' for the whole unfolding of the forest."""
    glued = check_combinatorics(t, set(cut))
    tris, parent = unfold_tree(unf, glued)
    nf = len(tris)
    depth = {}
    for f in range(nf):
        d, g = 0, f
        while parent[g] is not None:
            g = parent[g]
            d += 1
        depth[f] = d
    unsure = False
    for a in range(nf):
        for b in range(a + 1, nf):
            if parent.get(a) == b or parent.get(b) == a:
                continue
            pa, pb, common = a, b, set(t.faces[a]) & set(t.faces[b])
            while pa != pb:
                if depth[pa] >= depth[pb]:
                    pa = parent[pa]
                    common &= set(t.faces[pa])
                else:
                    pb = parent[pb]
                    common &= set(t.faces[pb])
            v, _ = classify(tris[a], tris[b], tol_exp, t.faces[a], t.faces[b], common)
            if v == "yes":
                return "yes"
            if v == "unsure":
                unsure = True
    return "unsure" if unsure else "no"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rows", type=int, default=10)
    ap.add_argument("--squeeze-log2", type=int, default=128)
    ap.add_argument("--s0-log2", type=int, default=128)
    ap.add_argument("--digits", type=int, default=300)
    ap.add_argument("--filters", type=int, default=3000)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    K, P = args.squeeze_log2, 1024 + 2 * args.squeeze_log2

    work = source.REPO / "build" / "small" / f"n{args.rows}"
    work.mkdir(parents=True, exist_ok=True)
    full = load("lean")
    small, _keep = make_variant(full, set(range(args.rows, full.n)))
    with contextlib.redirect_stdout(io.StringIO()):
        export_template.export(small, work)
    tj, mesh, grh = work / "template.json", work / "mesh.txt", work / "polyhedron.grh"
    forced = (work / "forced_rim.jsonl").read_text()
    common = ["--mesh", mesh, "--grh", grh, "--squeeze-log2", K, "--prec", P, "--rounds", 0]
    res = {"rows": args.rows, "faces": len(small.faces), "edges": len(small.edges), "squeeze_log2": -K,
           "s0_log2": -args.s0_log2}

    # 1. all rooted forests
    (work / "all").mkdir(exist_ok=True)
    run([LOOP, *common, "--edge-sets", work / "forced_rim.jsonl", "--out-dir", work / "all",
         "--dump", work / "all.jsonl"])
    forests = read_cuts(work / "all.jsonl")
    res["rooted_forests"] = len(forests)
    res["matrix_tree_count"] = matrix_tree_count(small)
    ok1 = len(forests) == res["matrix_tree_count"] == len(set(forests))

    # 2. branch filter against a direct count
    out = run([LOOP, *common, "--edge-sets", work / "forced_rim.jsonl", "--out-dir", work / "all",
               "--selftest-branch", args.filters], stdout=subprocess.PIPE).stdout
    res["branch_filter_selftest"] = json.loads(out)
    ok2 = res["branch_filter_selftest"]["mismatches"] == 0

    # 3. brute force
    getcontext().prec = args.digits
    t = load_json(tj)
    unf = Unfolder(K, args.digits, template=t)
    verdict = {cut: forest_overlaps(t, unf, cut, args.digits - 60) for cut in forests}
    res["brute_force"] = {v: sum(1 for x in verdict.values() if x == v) for v in ("yes", "no", "unsure")}

    # 4. complete search of minimal overlapping paths
    run([MOPE, "--mesh", mesh, "--squeeze-log2", K, "--prec", P, "--out", work / "paths.jsonl",
         "--ambiguous", work / "ambiguous.jsonl"], stdout=open(work / "search.json", "w"))
    search = json.loads((work / "search.json").read_text())
    paths = [json.loads(l) for l in (work / "paths.jsonl").read_text().splitlines() if l.strip()]
    seeds = [{"faces": [f["face_id"] for f in p["faces"]], "edges": [f["edge_id"] for f in p["faces"][1:]]}
             for p in paths]
    sets = sorted({tuple(sorted(set(s["edges"]))) for s in seeds})
    (work / "sets_all.jsonl").write_text(forced + "".join(json.dumps({"edges": list(e)}) + "\n" for e in sets))
    (work / "complete").mkdir(exist_ok=True)
    run([LOOP, *common, "--edge-sets", work / "sets_all.jsonl", "--out-dir", work / "complete",
         "--dump", work / "left_complete.jsonl"])
    left = set(read_cuts(work / "left_complete.jsonl"))
    nonoverlapping = {c for c, v in verdict.items() if v == "no"}
    res["complete_search"] = {"complete": search["complete"], "ambiguous_tests": search["ambiguous_tests"],
                              "paths": len(paths), "left_by_zdd": len(left),
                              "equals_nonoverlapping": left == nonoverlapping}
    ok4 = search["complete"] and left == nonoverlapping and res["brute_force"]["unsure"] == 0

    # 5. certified clauses remove only overlapping forests
    run([MOPE, "--mesh", mesh, "--squeeze-log2", K, "--prec", P, "--check-fans"], stdout=open(work / "fans.json", "w"))
    run([sys.executable, "-m", "durer.firstorder", "split-tree", "--template-json", tj, "--fans", work / "fans.json",
         "--depth", min(16, args.rows - 4), "--out", work / "split.jsonl"], stdout=subprocess.DEVNULL)
    leaves = [json.loads(l) for l in (work / "split.jsonl").read_text().splitlines() if l.strip()]
    cap = certify.Cap(tj)
    cert = certify.Certifier(cap, args.s0_log2)
    good_seeds = [s for s in seeds if cert.seed(s)[0]]
    good_leaves = [l for l in leaves if cert.leaf(l)[0]]
    gsets = sorted({tuple(sorted(set(s["edges"]))) for s in good_seeds})
    (work / "sets_cert.jsonl").write_text(forced + "".join(json.dumps({"edges": list(e)}) + "\n" for e in gsets))
    (work / "leaves_cert.jsonl").write_text("".join(json.dumps(l) + "\n" for l in good_leaves))
    (work / "cert").mkdir(exist_ok=True)

    def left_after(sets_file, leaves_file, name):
        cmd = [LOOP, *common, "--edge-sets", sets_file, "--out-dir", work / "cert", "--dump", work / name]
        if leaves_file:
            cmd += ["--branch-filters", leaves_file]
        run(cmd)
        return set(read_cuts(work / name))

    left_seeds = left_after(work / "sets_cert.jsonl", None, "left_seeds.jsonl")
    left_leaves = left_after(work / "forced_rim.jsonl", work / "leaves_cert.jsonl", "left_leaves.jsonl")
    left_both = left_after(work / "sets_cert.jsonl", work / "leaves_cert.jsonl", "left_both.jsonl")
    allset = set(forests)

    def wrongly_removed(left_set):
        return sum(1 for c in allset - left_set if verdict[c] != "yes")

    res["certified_clauses"] = {
        "seeds": f"{len(good_seeds)}/{len(seeds)}", "leaves": f"{len(good_leaves)}/{len(leaves)}",
        "removed_by_seeds": len(allset - left_seeds), "removed_by_leaves": len(allset - left_leaves),
        "removed_by_both": len(allset - left_both),
        "nonoverlapping_removed_by_seeds": wrongly_removed(left_seeds),
        "nonoverlapping_removed_by_leaves": wrongly_removed(left_leaves),
        "nonoverlapping_removed_by_both": wrongly_removed(left_both),
        "overlapping_left_by_both": sum(1 for c in left_both if verdict[c] == "yes"),
    }
    ok5 = (wrongly_removed(left_seeds) == 0 and wrongly_removed(left_leaves) == 0
           and wrongly_removed(left_both) == 0)
    res["pass"] = bool(ok1 and ok2 and ok4 and ok5)
    res["checks"] = {"forest_count": ok1, "branch_filter": ok2, "complete_search": ok4, "certified_sound": ok5}
    text = json.dumps(res, indent=1)
    print(text)
    if args.out:
        Path(args.out).write_text(text + "\n")
    if not res["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
