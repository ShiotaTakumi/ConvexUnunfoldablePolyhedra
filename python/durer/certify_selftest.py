"""End-to-end test of the seed certificate against exact unfoldings of random forests.

Usage:
  PYTHONPATH=python python3 -m durer.certify_selftest --template-json data/cells/cell0/template.json
        [--forests 3] [--squeeze-log2 128] [--s0-log2 128] [--seed 7] [--out result.json]

For uniformly random rooted forests, every pair of faces that share a vertex or an edge (and are
not glued neighbours) is unfolded along its tree path with python decimal (durer.verify_paths,
at the squeeze 2^-K), and classified as overlapping or separated. The same tree path is given to
durer.certify as a seed clause. A certified clause claims an overlap for every forest containing
the path and every 0 < s <= s0, so it must never be certified when the pair is separated in the
forest it came from ("separated but certified" must be 0). The other counts show how many of the
overlapping pairs the first-order certificate is able to decide.
"""

import argparse
import json
import random
from decimal import getcontext
from pathlib import Path

from . import certify
from .firstorder import wilson_forest
from .template import load_json
from .verify_forest import classify
from .verify_paths import Unfolder


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template-json", required=True)
    ap.add_argument("--forests", type=int, default=3)
    ap.add_argument("--squeeze-log2", type=int, default=128)
    ap.add_argument("--s0-log2", type=int, default=128)
    ap.add_argument("--digits", type=int, default=400)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    if args.squeeze_log2 < args.s0_log2:
        raise SystemExit("the test squeeze must be within the certified range")

    getcontext().prec = args.digits
    t = load_json(args.template_json)
    unf = Unfolder(args.squeeze_log2, args.digits, template=t)
    cap = certify.Cap(args.template_json)
    cert = certify.Certifier(cap, args.s0_log2)
    rng = random.Random(args.seed)
    counts = {"overlap_certified": 0, "overlap_not_certified": 0, "separated_not_certified": 0,
              "separated_but_certified": 0, "unsure_exact": 0}
    by_shared = {1: dict(counts), 2: dict(counts)}
    bad = []
    nf = len(t.faces)
    for it in range(args.forests):
        cut = wilson_forest(t, rng)
        nbr = {f: [] for f in range(nf)}
        for e in range(len(t.edges)):
            if e in cut or e in t.rim_edges:
                continue
            f, g = t.edge_faces[e]
            nbr[f].append((g, e))
            nbr[g].append((f, e))
        for A in range(nf):
            par = {A: (None, None)}
            order = [A]
            for f in order:
                for g, e in nbr[f]:
                    if g not in par:
                        par[g] = (f, e)
                        order.append(g)
            for B in range(A + 1, nf):
                shared = set(t.faces[A]) & set(t.faces[B])
                if not shared or par[B][0] == A:
                    continue
                path, crossed = [B], []
                while path[-1] != A:
                    f, e = par[path[-1]]
                    crossed.append(e)
                    path.append(f)
                path.reverse()
                crossed.reverse()
                common = set(t.faces[A])
                for f in path:
                    common &= set(t.faces[f])
                tri0, trik = unf.unfold_end_faces(path)
                verdict, _ = classify(tri0, trik, args.digits - 60, t.faces[A], t.faces[B], common)
                ok, _info = cert.seed({"faces": path, "edges": crossed})
                if verdict == "unsure":
                    key = "unsure_exact"
                elif verdict == "yes":
                    key = "overlap_certified" if ok else "overlap_not_certified"
                else:
                    key = "separated_but_certified" if ok else "separated_not_certified"
                    if ok and len(bad) < 10:
                        bad.append({"faces": path, "edges": crossed})
                counts[key] += 1
                by_shared[len(shared)][key] += 1
        print(f"forest {it + 1}: {counts}", flush=True)
    out = {"template": args.template_json, "forests": args.forests, "squeeze_log2": -args.squeeze_log2,
           "s0_log2": -args.s0_log2, "digits": args.digits, "seed": args.seed, **counts,
           "sharing_a_vertex": by_shared[1], "sharing_an_edge": by_shared[2], "bad_examples": bad}
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    if counts["separated_but_certified"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
