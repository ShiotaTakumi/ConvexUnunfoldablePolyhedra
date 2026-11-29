"""A smaller cap: one unit and a hub with two detectors (41 interior vertices instead of 68).

Usage (from the root of the repository):
  PYTHONPATH=python python3 -m durer.unit game                 (the frame game, exact, a few seconds)
  PYTHONPATH=python python3 -m durer.unit build [--out DIR]    (the cap in exact rationals, fo_zdd)
  PYTHONPATH=python python3 -m durer.unit certify [--out output/small/unit] [--s0-log2 128]
  PYTHONPATH=python python3 -m durer.unit certify --shallow --out output/small/unit_shallow --s0-log2 40

The template (docs/small.md 3) has a hub r, two halves (upper and lower), an extra corner V and
eight detectors. This cap keeps the hub and one unit, with five detectors:

  frame (6 vertices)
    r     the hub
    s     next to r, in the direction of U turned a little toward Y; seen from r it is less than
          90 degrees from X
    F     the satellite: from s, between U and Y. The branch s-F hanging from r has its moment less
          than 90 degrees from U and from Y, so it cannot hang from r when r leaves toward U or Y
    S_r   sealing vertex of r, on the edge s-Y (in the face r, s, Y)
    S_s   sealing vertex of s and of r, on the edge s-U (in the face r, U, s)
    S_F   sealing vertex of F, between U and Y
  detectors (7 vertices each: an anchor just behind the sealing vertex, and two pockets)
    D_r   watches r behind S_r, far apex s      r leaves toward X with the unit hanging from it
    D_q   watches r behind S_s, far apex U      r leaves through D_r
    G_s   watches s behind S_s, far apex U      s hangs from F as a leaf
    D_F1  watches F behind S_F, far apex Y      F is a leaf toward U or Y, or leaves through D_F2
    D_F2  watches F behind S_F, far apex U      the same, or F leaves through D_F1

`certify` rounds the cap to the scales of data/template (X, Y in units of 2^-168, H in units of
2^-296) and runs, on the rounded cap: fo_zdd (first-order model, clauses), durer.certify (the
clauses hold for all 0 < s <= 2^-K, interval arithmetic), durer.solid_of (the solid of four
copies: exact convexity checks, and durer.certify on each of the four cells) and durer.cover (the
clauses leave no rooted forest, exact). This is the computer part of a proof draft in the sense of
docs/proof.md; the lemmas there have not been checked by a person.
"""

import argparse
import collections
import contextlib
import io
import json
import math
import os
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

from . import export_template, frame, gadget, source
from .gadget import two
from .template import Template, stacked_faces

X, U, Y = (Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(0), Fr(1))
FRAME_NAMES = ("r", "s", "F", "S_r", "S_s", "S_F")
# name, watched vertex, sealing vertex, far apex
PARTS = [
    ("D_r", "r", "S_r", "s"),
    ("D_q", "r", "S_s", "U"),
    ("G_s", "s", "S_s", "U"),
    ("D_F1", "F", "S_F", "Y"),
    ("D_F2", "F", "S_F", "U"),
]
DEFAULTS = dict(a=20, tilt=5, b=8, sf=10, eta=9, zeta=6, f=20, bf=16, dj=20, gap=1)
# The same cap with every exponent made as small as a greedy descent allowed
# (tools/small/unit_descend.py): larger parts, a milder squeeze.
SHALLOW = dict(a=14, tilt=4, b=5, sf=4, eta=6, zeta=3, f=7, bf=2, dj=2, gap=1)


def deg(p, q):
    return math.degrees(math.atan2(float(q[1] - p[1]), float(q[0] - p[0]))) % 360


def frame_builder(p=None, **bits):
    p = dict(DEFAULTS, **(p or {}))
    a, g = p["a"], p["gap"]
    B = gadget.Builder(**bits)
    r = (Fr(7, 32), Fr(7, 16))
    B.add("r", r, t=Fr(1))
    s = tuple(r[i] + two(-a) * (U[i] - r[i]) + two(-(a + p["tilt"])) * (Y[i] - r[i]) for i in (0, 1))
    B.add("s", s, gap=g, face=("r", "U", "Y"))
    F = tuple(s[i] + two(-p["b"]) * (U[i] - s[i]) + 3 * two(-(p["b"] + 1)) * (Y[i] - s[i]) for i in (0, 1))
    B.add("F", F, gap=g, face=("s", "U", "Y"))
    B.sealing("S_r", "r", "Y", "s", two(-(a + 5)), 1 - two(-(a + 5)) - two(-(a + 33)), gap=g)
    B.sealing("S_s", "s", "U", "r", two(-(a + 7)), two(-16), gap=g)
    B.sealing("S_F", "F", "Y", "U", 3 * two(-(p["sf"] + 1)), two(-p["sf"]), gap=g)
    return B


def add_parts(B, p=None, parts=PARTS):
    p = dict(DEFAULTS, **(p or {}))
    g = p["gap"]
    kw = dict(gap_y=g, gaps_a=(g,) * 3, gaps_b=(g,) * 3)
    for name, v, S, T in parts:
        # the anchor just behind S as seen from v: |y - S| = 2^-eta |S - v|, moved toward T by a
        # 2^-zeta part of that length
        Pv, PT, PS = (B.P[B.index(x)] for x in (v, T, S))
        lv = math.hypot(float(PS[0] - Pv[0]), float(PS[1] - Pv[1]))
        lt = math.hypot(float(PT[0] - Pv[0]), float(PT[1] - Pv[1]))
        shift = round(math.log2(lt / lv))
        B.detector(name, v, T, S, two(-p["f"]), at=two(-(p["eta"] + p["zeta"] + shift)), as_=1 - two(-p["eta"]),
                   bf=p["bf"], dj=p["dj"], **kw)
    return B


def builder(p=None, parts=PARTS, **bits):
    return add_parts(frame_builder(p, **bits), p, parts)


def game_detectors(parts=PARTS):
    return [(name, v, S, S, T) for name, v, S, T in parts]


def to_template(B):
    """The cap on the scales of data/template; its coordinates must lie on these grids."""
    qx, qh = 1 << source.XY_BITS, 1 << source.H_BITS
    ints = []
    for (x, y), h in zip(B.P, B.H):
        if (x * qx).denominator != 1 or (y * qx).denominator != 1 or (h * qh).denominator != 1:
            raise ValueError("the cap is not on the grid of data/template")
        ints.append((int(x * qx), int(y * qx), int(h * qh)))
    births = [tuple(r["birth"]) for r in B.rows]
    return Template(ints, stacked_faces(births), names=list(B.names), birth=births)


def show_found(out, names, show=12):
    """The forests fo_zdd found without overlap: where the frame vertices hang."""
    path = Path(out) / "nonoverlapping.jsonl"
    if not path.exists():
        return
    fn = [n for n in names[3:] if n in FRAME_NAMES]
    pat = collections.Counter()
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        par = row["parent"]
        pat[tuple(names[par[names.index(n)]] for n in fn)] += 1
    print("forests found without overlap:", len(rows), " parents of", fn)
    for k, c in pat.most_common(show):
        print("   %4d  " % c + "  ".join(f"{a}->{b}" for a, b in zip(fn, k)))


def depth(B):
    dmin = min(math.hypot(float(B.P[i][0] - B.P[j][0]), float(B.P[i][1] - B.P[j][1]))
               for i in range(len(B.P)) for j in range(i))
    tmin = min(abs(float(r["t"])) for r in B.rows)
    return {"log2_min_distance": round(math.log2(dmin), 1), "log2_min_prominence": round(math.log2(tmin), 1)}


def game(p=None, parts=PARTS, show=12):
    B = frame_builder(p)
    P = {n: B.P[i] for i, n in enumerate(B.names)}
    for v, others in (("r", ["X", "U", "Y", "s", "F", "S_r", "S_s"]), ("s", ["U", "Y", "r", "F", "S_r", "S_s"]),
                      ("F", ["U", "Y", "s", "S_F"])):
        print(f"directions from {v} (degrees):", " ".join(f"{o} {deg(P[v], P[o]):.2f}" for o in others))
    fr = frame.Frame(B)
    D = game_detectors(parts)
    print(f"frame: {fr.n - 3} interior vertices, {fr.cap.forest_count()} rooted forests, "
          f"{len(fr.forests)} without a first-order overlap")
    al = fr.alive(D)
    print(f"alive with the {len(D)} detectors: {len(al)}")
    for par in al[:show]:
        print("   ", fr.describe(par))
    for skip in [d[0] for d in D]:
        a2 = fr.alive([d for d in D if d[0] != skip])
        print(f"without {skip}: {len(a2)} alive" + ((", for example " + fr.describe(a2[0])) if a2 else ""))
    return len(al)


def build(out, p=None, parts=PARTS, all_valid=0, timeout=600):
    B = builder(p, parts)
    res = B.decide(out, all_valid=all_valid, timeout=timeout)
    res.update(depth(B), interior=len(B.P) - 3)
    Path(out, "names.json").write_text(json.dumps(B.names) + "\n")
    return B, res


def _run(cmd, **kw):
    env = dict(os.environ, PYTHONPATH=str(source.REPO / "python"))
    return subprocess.run([sys.executable, "-m"] + cmd, cwd=source.REPO, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, **kw)


def certify(out, s0_log2=128, p=None, parts=PARTS):
    """Round, decide, certify, build the solid, cover. `out` is relative to the repository (the
    certificates record the paths). Returns a summary dict (also written to out/summary.json)."""
    out = Path(out)
    (source.REPO / out).mkdir(parents=True, exist_ok=True)
    B = builder(p, parts, xy_bits=source.XY_BITS, h_bits=source.H_BITS)
    summary = {"parameters": dict(DEFAULTS, **(p or {})), "interior_vertices": len(B.P) - 3, "vertices": len(B.P),
               "solid_vertices": 4 * (len(B.P) - 3) + 4, **depth(B)}
    res = B.decide(source.REPO / out / "fo_zdd")
    summary["fo_zdd"] = {k: res.get(k) for k in ("convex", "rooted_forests", "remaining", "nonoverlapping_found",
                                                  "clauses", "paths", "rounds")}
    (source.REPO / out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    if res.get("remaining") != "0":
        return summary
    t = to_template(B)
    with contextlib.redirect_stdout(io.StringIO()):
        export_template.export(t, source.REPO / out / "cap", extra={"source": {"made_by": "python -m durer.unit certify"}})
    leaves, seeds = out / "leaves.jsonl", out / "seeds.jsonl"
    (source.REPO / leaves).write_text((source.REPO / out / "fo_zdd" / "clauses.jsonl").read_text())
    (source.REPO / seeds).write_text((source.REPO / out / "fo_zdd" / "paths.jsonl").read_text())
    cert = out / f"certificate_s{s0_log2}.json"
    pr = _run(["durer.certify", "--template-json", str(out / "cap" / "template.json"), "--leaves", str(leaves),
               "--seeds", str(seeds), "--s0-log2", str(s0_log2), "--out", str(cert)])
    summary["certify"] = {"s0_log2": -s0_log2, "exit": pr.returncode, "lines": pr.stdout.strip().splitlines()[-2:]}
    if pr.returncode == 0:
        pr = _run(["durer.solid_of", "--template-json", str(out / "cap" / "template.json"), "--out-root",
                   str(out / "solid"), "--leaves", str(leaves), "--seeds", str(seeds), "--s0-log2", str(s0_log2)])
        summary["solid"] = {"exit": pr.returncode, "lines": pr.stdout.strip().splitlines()[-8:]}
    if pr.returncode == 0:
        pr = _run(["durer.cover", "--cap", str(out / "cap"), "--cells", str(out / "solid"), "--leaves", str(leaves),
                   "--seeds", str(seeds), "--work", str(out / "cover"), "--out", str(out / "cover.json")])
        cov = json.loads((source.REPO / out / "cover.json").read_text()) if pr.returncode == 0 else {}
        summary["cover"] = {"exit": pr.returncode, "remaining": cov.get("remaining"), "covered": cov.get("covered"),
                            "leaves": cov.get("leaves"), "seed_edge_sets": cov.get("seed_edge_sets"),
                            "rooted_forests": cov.get("rooted_forests")}
        if pr.returncode != 0:
            summary["cover"]["lines"] = pr.stdout.strip().splitlines()[-4:]
    (source.REPO / out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["game", "build", "certify"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--s0-log2", type=int, default=128)
    ap.add_argument("--all-valid", type=int, default=0)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--shallow", action="store_true", help="the coarser exponents (SHALLOW) as defaults")
    for k in DEFAULTS:
        ap.add_argument("--" + k, type=int, default=None)
    args = ap.parse_args(argv)
    base = SHALLOW if args.shallow else DEFAULTS
    p = {k: base[k] if getattr(args, k) is None else getattr(args, k) for k in DEFAULTS}
    if args.command == "game":
        if game(p):
            raise SystemExit(1)
    elif args.command == "build":
        out = args.out or "build/unit"
        B, res = build(out, p, all_valid=args.all_valid, timeout=args.timeout)
        print(json.dumps(res))
        show_found(out, B.names)
    else:
        summary = certify(args.out or "output/small/unit", s0_log2=args.s0_log2, p=p)
        print(json.dumps(summary, indent=1))
        if not summary.get("cover", {}).get("covered"):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
