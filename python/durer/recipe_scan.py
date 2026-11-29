"""Run many modified recipes through fo_zdd in parallel (a tool for docs/small.md, not part of the proof).

Usage:
  PYTHONPATH=python python3 -m durer.recipe_scan sensitivity --bits 20 --workers 8 --out output/small/sensitivity_b20.jsonl

sensitivity: for every row and every one of its three parameters (the two smaller barycentric
coordinates and the prominence), round that parameter alone to `bits` significant bits and ask
whether every rooted forest still overlaps in the first-order model.
"""

import argparse
import json
import os
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path

from . import recipe, source


def with_param(rows, k, which, bits):
    """rows with one parameter of row k rounded: which = 0, 1 (smallest, middle barycentric
    coordinate; the largest is 1 minus the others) or 2 (prominence)."""
    out = [dict(r) for r in rows]
    r = out[k - 3]
    if which == 2:
        r["t"] = recipe.round_bits(r["t"], bits)
        return out
    lam = list(r["bary"])
    order = sorted(range(3), key=lambda j: lam[j])
    j = order[which]
    lam[j] = recipe.round_bits(lam[j], bits)
    lam[order[2]] = 1 - lam[order[0]] - lam[order[1]]
    r["bary"] = tuple(lam)
    return out


def _job(args):
    tag, rows, work = args
    res = recipe.decide(rows, work)
    res["tag"] = tag
    if res.get("convex") and res.get("remaining") is not None:
        res["all_overlap"] = (res["remaining"] == "0" and res["nonoverlapping_found"] == 0)
    else:
        res["all_overlap"] = False
    return res


def run(jobs, workers, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            if line.strip():
                done.add(json.dumps(json.loads(line)["tag"]))
    jobs = [j for j in jobs if json.dumps(j[0]) not in done]
    results = []
    with Pool(workers) as pool, open(out, "a") as f:
        for res in pool.imap_unordered(_job, jobs):
            f.write(json.dumps(res) + "\n")
            f.flush()
            results.append(res)
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["sensitivity"])
    ap.add_argument("--bits", type=int, default=20)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    rows = recipe.template_recipe()
    base = source.REPO / "build" / "recipe" / "scan"
    jobs = []
    for k in range(3, len(rows) + 3):
        for which in range(3):
            tag = {"row": k, "param": which, "bits": args.bits}
            jobs.append((tag, with_param(rows, k, which, args.bits), str(base / f"r{k}_p{which}_b{args.bits}")))
    run(jobs, args.workers, args.out)


if __name__ == "__main__":
    main()
