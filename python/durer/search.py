"""Run the overlapping-path search and count the unfoldings that avoid every recorded path.

Usage:
  PYTHONPATH=python python3 -m durer.search --squeeze-log2 K --prec P [--max-len L] [--max-nodes N]

Steps:
  1. cpp/mope_search (this repository) enumerates the minimal overlapping path unfoldings of the
     cap at squeeze s = 2^-K with P-bit arithmetic (optionally only paths of at most L faces).
  2. Each recorded path gives the set of its glued edges (edge_id of faces 1..k). Duplicates are
     removed, and the two forced rim edges are appended.
  3. The ZDD binary of CountingNonoverlappingUnfoldings removes every rooted forest whose
     unfolding contains a recorded path, and counts the rest.

If the search is not complete (length limit or node limit), the count is an upper bound for the
number of nonoverlapping unfoldings at that squeeze and precision: every removed forest does
overlap (the recorded path overlaps), but some overlapping ones may remain. These are numerical
results (floating point with P bits, not interval arithmetic).

Outputs go to output/template/K<K>_P<P>[_L<L>]/: paths.jsonl, ambiguous.jsonl, search.json,
edge_sets.jsonl, count.json.
"""

import argparse
import json
import subprocess
from pathlib import Path

from . import source, zdd

BIN = source.REPO / "cpp" / "mope_search" / "build" / "mope_search"
DATA = source.REPO / "data" / "template"


def edge_sets_from_paths(paths_file):
    sets = set()
    with open(paths_file) as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            edges = tuple(sorted({face["edge_id"] for face in rec["faces"][1:]}))
            sets.add(edges)
    return sorted(sets, key=lambda e: (len(e), e))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--squeeze-log2", type=int, required=True, help="K, the squeeze is s = 2^-K")
    ap.add_argument("--prec", type=int, required=True, help="bits of the MPFR numbers")
    ap.add_argument("--max-len", type=int, default=None, help="longest path (number of faces) searched")
    ap.add_argument("--max-nodes", type=int, default=None)
    ap.add_argument("--bases", default="all")
    ap.add_argument("--data-dir", type=Path, default=DATA, help="mesh.txt, polyhedron.grh, forced_rim.jsonl (default data/template)")
    ap.add_argument("--out-root", type=Path, default=source.REPO / "output" / "template",
                    help="the run directory K<K>_P<P>[_L<L>] is made here")
    args = ap.parse_args(argv)

    name = f"K{args.squeeze_log2}_P{args.prec}" + (f"_L{args.max_len}" if args.max_len else "")
    if args.max_nodes:
        name += f"_N{args.max_nodes}"
    out = args.out_root / name
    data = args.data_dir
    out.mkdir(parents=True, exist_ok=True)

    cmd = [str(BIN), "--mesh", str(data / "mesh.txt"), "--squeeze-log2", str(args.squeeze_log2),
           "--prec", str(args.prec), "--out", str(out / "paths.jsonl"),
           "--ambiguous", str(out / "ambiguous.jsonl"), "--bases", args.bases]
    if args.max_len:
        cmd += ["--max-len", str(args.max_len)]
    if args.max_nodes:
        cmd += ["--max-nodes", str(args.max_nodes)]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True)
    summary = json.loads(proc.stdout)
    (out / "search.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(f"search: {summary['total_nodes']} nodes, {summary['written_paths']} paths, "
          f"{summary['ambiguous_tests']} ambiguous tests, {summary['seconds']:.1f} s, complete={summary['complete']}")

    sets = edge_sets_from_paths(out / "paths.jsonl")
    forced = (data / "forced_rim.jsonl").read_text()
    with open(out / "edge_sets.jsonl", "w") as f:
        f.write(forced)
        for e in sets:
            f.write(json.dumps({"edges": list(e)}) + "\n")
    res = zdd.run(data / "polyhedron.grh", out / "edge_sets.jsonl")
    count = {
        "squeeze_log2": -args.squeeze_log2,
        "prec_bits": args.prec,
        "max_len": args.max_len,
        "search_complete": summary["complete"],
        "distinct_edge_sets": len(sets),
        "ambiguous_tests": summary["ambiguous_tests"],
        "rooted_forests": "450781154655071015184042386828186604506624",
        "remaining_forests": res["non_overlapping_count"],
        "zdd_ms": res["phase4_ms"] + res.get("phase5_ms", 0.0),
        "kind": "numerical (MPFR, round to nearest), not interval arithmetic",
        "meaning": ("number of nonoverlapping unfoldings" if summary["complete"]
                    else "upper bound for the number of nonoverlapping unfoldings"),
    }
    (out / "count.json").write_text(json.dumps(count, indent=1) + "\n")
    print(f"distinct edge sets: {len(sets)}; forests left after removing them: {res['non_overlapping_count']}"
          f" ({count['meaning']})")


if __name__ == "__main__":
    main()
