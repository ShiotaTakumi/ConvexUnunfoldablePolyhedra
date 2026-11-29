"""Smaller templates: take stacked rows out of the template and see whether the property survives.

Usage:
  PYTHONPATH=python python3 -m durer.variants --list
  PYTHONPATH=python python3 -m durer.variants --run NAME [NAME ...] [--squeeze-log2 128 --prec 1280]
                                              [--seed-len 10] [--rounds 300] [--batch 5] [--jobs 6]
  PYTHONPATH=python python3 -m durer.variants --run all ...

The template is a stacked triangulation, so removing a row together with every row put into one
of its triangles gives again a stacked triangulation (the faces are rebuilt by stacking). The
candidates are:
  leaf_<r>    the last row of a pocket (1 row; 70 rows left)
  pocket_<r>  a whole pocket of 3 rows starting at row r (68 rows left)
  anchor_<r>  a "y" anchor with its two pockets (7 rows; 64 rows left)

For each variant:
  1. exact checks (integers): stacked triangulation, tiling, heights, strict convexity of the cap
     for every squeeze, slope bound; the number of rooted forests (matrix-tree theorem);
  2. numerical screening at squeeze 2^-K with P bits: mope_search up to --seed-len faces gives the
     first overlapping paths, then survivor_loop draws forests from what is left for --rounds
     rounds of --batch forests. If a drawn forest has no overlapping pair, the variant does not
     keep the property at this squeeze ("fails"); the forest is rechecked by verify_forest.
     Otherwise the variant "survives the screening" (not a proof: forests may remain).
Data go to data/variants/<name>/ (generated), results to output/variants/<name>/.
"""

import argparse
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import source
from .template import load, make_variant, canonical_cycle, remove_vertex_hull

REPO = source.REPO
# Binaries: by default the pinned copies in build/variants_bin/ (so that rebuilding the tools for
# other work does not change a screening in progress), else the tools' own build directories.
BIN_DIR = REPO / "build" / "variants_bin"


def binaries(bin_dir):
    d = Path(bin_dir) if bin_dir else BIN_DIR
    mope, loop = d / "mope_search", d / "survivor_loop"
    if not (mope.exists() and loop.exists()):
        mope = REPO / "cpp" / "mope_search" / "build" / "mope_search"
        loop = REPO / "cpp" / "survivor_loop" / "build" / "survivor_loop"
    return mope, loop


def sha256(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stacking_tree(t):
    parent = {}
    for k, tri in enumerate(t.birth):
        r = 3 + k
        p = max(tri)
        parent[r] = p if p >= 3 else None
    kids = {r: [] for r in range(t.n)}
    for r, p in parent.items():
        if p is not None:
            kids[p].append(r)

    def desc(r):
        out = {r}
        for c in kids[r]:
            out |= desc(c)
        return out

    return parent, kids, desc


def candidates(t):
    parent, kids, desc = stacking_tree(t)
    out = {}
    for r in range(3, t.n):
        if not kids[r]:
            out[f"leaf_{r}"] = [r]
    for r in range(3, t.n):
        p = parent[r]
        if p is not None and t.names[p].endswith(("_y", "_y0", "_y1")) and len(desc(r)) == 3:
            out[f"pocket_{r}"] = sorted(desc(r))
    for r in range(3, t.n):
        if t.names[r].endswith(("_y", "_y0", "_y1")) and len(desc(r)) == 7:
            out[f"anchor_{r}"] = sorted(desc(r))
    # any single interior row, the hole retriangulated by the lower convex hull
    for r in range(3, t.n):
        out[f"vertex_{r}"] = [r]
    return out


class Quiet:
    """Report for check_template that collects lines and raises on failure."""

    def __init__(self):
        self.lines = []

    def ok(self, msg):
        self.lines.append("PASS  " + msg)

    def info(self, msg):
        self.lines.append("INFO  " + msg)

    def require(self, cond, msg):
        if not cond:
            self.lines.append("FAIL  " + msg)
            raise ValueError(msg)
        self.ok(msg)


def run_variant(name, removed, args):
    from . import check_template as ct
    from .count_trees import matrix_tree_count
    from .export_template import export

    t0 = load("lean")
    if name.startswith("vertex_"):
        t, keep = remove_vertex_hull(t0, removed[0])
    else:
        t, keep = make_variant(t0, removed)
    data_dir = REPO / "data" / "variants" / name
    out_dir = REPO / "output" / "variants" / name
    out_dir.mkdir(parents=True, exist_ok=True)
    export(t, data_dir, extra={"variant": {"name": name, "removed_rows": sorted(removed),
                                           "kept_original_rows": keep}})
    MOPE, LOOP = binaries(args.bin_dir)
    res = {"name": name, "removed_rows": sorted(removed), "rows": t.n, "faces": len(t.faces),
           "solid_vertices": 4 + 4 * (t.n - 3), "squeeze_log2": -args.squeeze_log2, "prec_bits": args.prec,
           "binaries": {"mope_search": sha256(MOPE)[:16], "survivor_loop": sha256(LOOP)[:16]}}

    rep = Quiet()
    try:
        ct.check_combinatorics(rep, t)
        if t.birth is not None:
            ct.check_birth(rep, t)
        ct.check_plane(rep, t)
        ct.check_heights(rep, t)
        ct.check_convexity(rep, t)
        ct.check_slopes(rep, t)
        res["exact_checks"] = "pass"
    except ValueError as e:
        res["exact_checks"] = f"fail: {e}"
    (out_dir / "checks.txt").write_text("\n".join(rep.lines) + "\n")
    if res["exact_checks"] != "pass":
        res["verdict"] = "not a valid convex cap"
        (out_dir / "result.json").write_text(json.dumps(res, indent=1) + "\n")
        return res
    res["rooted_forests"] = str(matrix_tree_count(t))

    # numerical screening
    seed_paths = out_dir / "seed_paths.jsonl"
    p = subprocess.run([str(MOPE), "--mesh", str(data_dir / "mesh.txt"), "--squeeze-log2", str(args.squeeze_log2),
                        "--prec", str(args.prec), "--max-len", str(args.seed_len), "--out", str(seed_paths)],
                       stdout=subprocess.PIPE, text=True, check=True)
    seed = json.loads(p.stdout)
    sets = set()
    for line in seed_paths.read_text().splitlines():
        rec = json.loads(line)
        sets.add(tuple(sorted({f["edge_id"] for f in rec["faces"][1:]})))
    seed_sets = out_dir / "seed_edge_sets.jsonl"
    seed_sets.write_text((data_dir / "forced_rim.jsonl").read_text()
                         + "".join(json.dumps({"edges": list(e)}) + "\n" for e in sorted(sets)))
    res["seed"] = {"max_len": args.seed_len, "nodes": seed["total_nodes"], "paths": len(sets),
                   "ambiguous_tests": seed["ambiguous_tests"]}
    loop_dir = out_dir / "loop"
    loop_dir.mkdir(exist_ok=True)
    subprocess.run([str(LOOP), "--mesh", str(data_dir / "mesh.txt"), "--grh", str(data_dir / "polyhedron.grh"),
                    "--edge-sets", str(seed_sets), "--squeeze-log2", str(args.squeeze_log2), "--prec", str(args.prec),
                    "--out-dir", str(loop_dir), "--rounds", str(args.rounds), "--batch", str(args.batch),
                    "--seed", str(args.seed)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    summ = json.loads((loop_dir / "summary.json").read_text())
    res["loop"] = {k: summ[k] for k in ("rounds", "forests_drawn", "paths_added", "remaining", "stop",
                                        "ambiguous_pairs_total", "recheck_failures", "zdd_nodes", "seconds")}
    if summ["stop"] == "nonoverlapping-forest":
        rel = lambda path: str(Path(path).relative_to(REPO))   # keep absolute paths out of the results
        v = subprocess.run([sys.executable, "-m", "durer.verify_forest", rel(loop_dir / "nonoverlapping.json"),
                            "--squeeze-log2", str(args.squeeze_log2),
                            "--digits", str(500 + args.squeeze_log2 * 7 // 10),
                            "--template-json", rel(data_dir / "template.json"),
                            "--out", rel(loop_dir / "nonoverlapping_verify.json")],
                           stdout=subprocess.DEVNULL, env={"PYTHONPATH": str(REPO / "python")}, cwd=REPO, check=True)
        ver = json.loads((loop_dir / "nonoverlapping_verify.json").read_text())
        res["recheck"] = {k: ver[k] for k in ("overlapping_pairs", "separated_pairs", "unsure_pairs",
                                              "closest_separated_pair")}
        # the same forest at twice the squeeze exponent (deeper in the first-order regime)
        K2 = 2 * args.squeeze_log2
        subprocess.run([sys.executable, "-m", "durer.verify_forest", rel(loop_dir / "nonoverlapping.json"),
                        "--squeeze-log2", str(K2), "--digits", str(500 + K2 * 7 // 10),
                        "--template-json", rel(data_dir / "template.json"),
                        "--out", rel(loop_dir / f"nonoverlapping_verify_K{K2}.json")],
                       stdout=subprocess.DEVNULL, env={"PYTHONPATH": str(REPO / "python")}, cwd=REPO, check=True)
        ver2 = json.loads((loop_dir / f"nonoverlapping_verify_K{K2}.json").read_text())
        res["recheck_squeeze_log2"] = {"squeeze_log2": -K2, "overlapping_pairs": ver2["overlapping_pairs"],
                                       "unsure_pairs": ver2["unsure_pairs"],
                                       "closest_separated_pair": ver2["closest_separated_pair"]}
        ok = (ver["overlapping_pairs"] == 0 and ver["unsure_pairs"] == 0
              and ver2["overlapping_pairs"] == 0 and ver2["unsure_pairs"] == 0)
        res["verdict"] = ("fails: a rooted forest unfolds without overlap (two implementations agree)" if ok
                          else "fails in C++ but the recheck disagrees; look at it")
    elif summ["stop"] == "none-left":
        res["verdict"] = "no forest left: every rooted forest overlaps (numerically)"
    elif summ["stop"] == "undecided-forest":
        res["verdict"] = "undecided: a drawn forest has only ambiguous pairs"
    else:
        res["verdict"] = "survives the screening (not a proof)"
    (out_dir / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--run", nargs="*", default=None)
    ap.add_argument("--squeeze-log2", type=int, default=128)
    ap.add_argument("--prec", type=int, default=1280)
    ap.add_argument("--seed-len", type=int, default=10)
    ap.add_argument("--rounds", type=int, default=300)
    ap.add_argument("--batch", type=int, default=5)
    ap.add_argument("--seed", type=int, default=20261128)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--custom", nargs="*", default=[],
                    help="extra variants NAME=r1,r2,... (rows to remove; the rows stacked into them are added)")
    ap.add_argument("--tag", default="", help="suffix of the result directories (e.g. a longer screening)")
    ap.add_argument("--bin-dir", default=None, help="directory with mope_search and survivor_loop (default build/variants_bin)")
    args = ap.parse_args(argv)

    t0 = load("lean")
    cands = candidates(t0)
    _, _, desc = stacking_tree(t0)
    for spec in args.custom:
        name, rows = spec.split("=")
        removed = set()
        for r in rows.split(","):
            removed |= desc(int(r))
        cands[name] = sorted(removed)
    if args.list or args.run is None:
        for name, rows in cands.items():
            print(f"{name:12s} rows {rows}")
        return
    names = list(cands) if args.run == ["all"] else args.run
    if args.tag:
        cands = {n + args.tag: cands[n] for n in names}
        names = [n + args.tag for n in names]
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(run_variant, n, cands[n], args): n for n in names}
        for f in futs:
            r = f.result()
            loop = r.get("loop", {})
            print(f"{r['name']:12s} rows {r['rows']:2d}  {r['verdict']}"
                  + (f"  [{loop.get('stop')}, drawn {loop.get('forests_drawn')}, remaining {loop.get('remaining')}]" if loop else ""),
                  flush=True)


if __name__ == "__main__":
    main()
