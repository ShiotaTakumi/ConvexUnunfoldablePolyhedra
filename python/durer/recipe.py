"""A cap as a recipe: every interior vertex by its place inside the triangle it is put into.

Usage:
  PYTHONPATH=python python3 -m durer.recipe show                      (the recipe of the template)
  PYTHONPATH=python python3 -m durer.recipe test --bits 1 [--gamma 1] [--drop 25,28] [--out DIR]

The template is a stacked triangulation: row k (k >= 3) is put into a triangle (a, b, c) of earlier
rows. Its place is given by barycentric coordinates (la, lb, lc), la + lb + lc = 1, and by its
prominence t > 0, the height above the plane of the roof through a, b, c:

    P_k = la P_a + lb P_b + lc P_c,        h_k = la h_a + lb h_b + lc h_c + t.

In the template most of these numbers are close to powers of two (for example (2^-64, 1, 2^-32)
up to the normalisation), so the recipe is a much shorter description than the 168-bit
coordinates. `test` builds a cap from a modified recipe (numbers rounded to a few significant bits,
exponents scaled by gamma, rows dropped), checks exactly that it is a strictly convex stacked cap,
and asks fo_zdd whether some rooted forest has no overlap in the first-order model.

This is a tool for looking for simpler or smaller caps (docs/small.md); it is not part of the proof.
"""

import argparse
import json
import subprocess
from fractions import Fraction
from math import log2
from pathlib import Path

from . import fo, source
from .template import Template, load, stacked_faces

FO_ZDD = source.REPO / "cpp" / "survivor_loop" / "build" / "fo_zdd"


def _lg(fr):
    fr = Fraction(fr)
    return log2(fr.numerator) - log2(fr.denominator)


def extract(t):
    """The recipe of a stacked template: one dict per interior row."""
    P = [(Fraction(r[0]), Fraction(r[1])) for r in t.rows]
    H = [Fraction(r[2]) for r in t.rows]
    rows = []
    for k in range(3, t.n):
        a, b, c = t.birth[k - 3]
        det = (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])
        lb = ((P[k][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[k][1] - P[a][1]) * (P[c][0] - P[a][0])) / det
        lc = ((P[b][0] - P[a][0]) * (P[k][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[k][0] - P[a][0])) / det
        la = 1 - lb - lc
        tt = H[k] - (la * H[a] + lb * H[b] + lc * H[c])
        rows.append({"name": t.names[k] if t.names else str(k), "birth": (a, b, c), "bary": (la, lb, lc), "t": tt})
    return rows


def template_recipe():
    """The recipe of the template with the heights in units of the apex (h_r = 1)."""
    t = load("lean")
    rows = extract(t)
    unit = Fraction(t.rows[3][2])
    scale = Fraction(1 << 168)
    for r in rows:
        r["t"] = r["t"] / unit
    assert scale  # the plane coordinates do not enter the barycentric coordinates
    return rows


def round_bits(x, bits):
    """x > 0 rounded to `bits` significant bits (bits = 1: the nearest power of two in ratio)."""
    x = Fraction(x)
    e = int(_lg(x) // 1)                      # 2^e <= x < 2^(e+1) up to rounding of the log
    while Fraction(2) ** e > x:
        e -= 1
    while Fraction(2) ** (e + 1) <= x:
        e += 1
    if bits == 1:
        return Fraction(2) ** (e + 1) if x * x > Fraction(2) ** (2 * e + 1) else Fraction(2) ** e
    step = Fraction(2) ** (e - bits + 1)
    return round(x / step) * step


def simplify(rows, bits=1, gamma=1.0, tbits=None, keep_exact=()):
    """Round the two smaller barycentric coordinates and the prominence of every row; scale their
    exponents by gamma (toward 1). The largest coordinate becomes 1 minus the others; two
    coordinates that are both close to 1/2 are kept equal."""
    tbits = bits if tbits is None else tbits
    out = []
    for i, r in enumerate(rows):
        if (i + 3) in keep_exact:
            out.append(dict(r))
            continue
        lam = list(r["bary"])
        order = sorted(range(3), key=lambda j: lam[j])
        new = [None] * 3

        def squash(x):
            if gamma == 1.0:
                return round_bits(x, bits)
            e = _lg(x) * gamma
            return round_bits(Fraction(2) ** round(e) if bits == 1 else Fraction(2 ** (e - round(e))).limit_denominator(1 << 20) * Fraction(2) ** round(e), bits)

        small, mid, big = order
        if lam[mid] > Fraction(3, 8) and lam[big] < Fraction(5, 8) and lam[small] < Fraction(1, 16):
            new[small] = squash(lam[small])
            new[mid] = new[big] = (1 - new[small]) / 2
        else:
            new[small] = squash(lam[small])
            new[mid] = squash(lam[mid])
            new[big] = 1 - new[small] - new[mid]
        if min(new) <= 0:
            raise ValueError(f"row {i + 3}: rounding left the triangle")
        tt = r["t"]
        if gamma != 1.0:
            e = _lg(tt) * gamma
            tt = Fraction(2) ** round(e)
        out.append({"name": r["name"], "birth": r["birth"], "bary": tuple(new), "t": round_bits(tt, tbits)})
    return out


def drop(rows, removed):
    """Remove rows (numbers as in the list, starting at 3) and every row stacked on them."""
    removed = set(removed)
    changed = True
    while changed:
        changed = False
        for i, r in enumerate(rows):
            k = i + 3
            if k not in removed and any(v in removed for v in r["birth"]):
                removed.add(k)
                changed = True
    keep = [0, 1, 2] + [i + 3 for i in range(len(rows)) if (i + 3) not in removed]
    idx = {v: j for j, v in enumerate(keep)}
    out = []
    for i, r in enumerate(rows):
        if (i + 3) in removed:
            continue
        out.append({"name": r["name"], "birth": tuple(idx[v] for v in r["birth"]), "bary": r["bary"], "t": r["t"]})
    return out, keep


def coordinates(rows, rim=((0, 0), (1, 0), (0, 1))):
    """Exact plan points and heights of a recipe."""
    P = [(Fraction(x), Fraction(y)) for x, y in rim]
    H = [Fraction(0)] * 3
    for r in rows:
        a, b, c = r["birth"]
        la, lb, lc = r["bary"]
        P.append((la * P[a][0] + lb * P[b][0] + lc * P[c][0], la * P[a][1] + lb * P[b][1] + lc * P[c][1]))
        H.append(la * H[a] + lb * H[b] + lc * H[c] + r["t"])
    return P, H


def _common_int(values):
    den = 1
    for v in values:
        d = Fraction(v).denominator
        from math import gcd
        den = den * d // gcd(den, d)
    return [int(Fraction(v) * den) for v in values], den


def to_template(rows):
    """A Template with integer coordinates (common denominators cleared), stacked faces and the
    stacking edge order."""
    P, H = coordinates(rows)
    xy, _ = _common_int([c for p in P for c in p])
    hh, _ = _common_int(H)
    ints = [(xy[2 * i], xy[2 * i + 1], hh[i]) for i in range(len(P))]
    birth = [r["birth"] for r in rows]
    return Template(ints, stacked_faces(birth), names=["X", "U", "Y"] + [r["name"] for r in rows], birth=birth)


def to_cap(rows):
    """The first-order cap of a recipe; raises ValueError if it is not a strictly convex stacked cap."""
    t = to_template(rows)
    for k in range(3, t.n):
        if min(rows[k - 3]["bary"]) <= 0:
            raise ValueError(f"row {k} is not inside its triangle")
    return fo.from_template(t)


def decide(rows, work, batch=8, per_sample=3, max_rounds=None, seed=None, all_valid=0, timeout=None):
    """Run fo_zdd on a recipe. Returns the summary dict, with "convex": False if the recipe is not
    a strictly convex cap."""
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    try:
        cap = to_cap(rows)
    except ValueError as e:
        return {"convex": False, "reason": str(e)}
    fo.write_table(cap, work / "table.txt")
    fo.write_grh(cap, work / "polyhedron.grh")
    cmd = [str(FO_ZDD), "--grh", str(work / "polyhedron.grh"), "--table", str(work / "table.txt"),
           "--out-dir", str(work), "--batch", str(batch), "--per-sample", str(per_sample), "--quiet"]
    if max_rounds:
        cmd += ["--max-rounds", str(max_rounds)]
    if seed is not None:
        cmd += ["--seed", str(seed)]
    if all_valid:
        cmd += ["--all-valid", str(all_valid)]
    try:
        out = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout).stdout
    except subprocess.TimeoutExpired:
        return {"convex": True, "timeout": True, "vertices": cap.n}
    res = json.loads(out)
    res["convex"] = True
    return res


def show(rows):
    for i, r in enumerate(rows):
        la, lb, lc = r["bary"]

        def f(x):
            return f"2^{_lg(x):7.2f}" if x < Fraction(1, 4) else f"{float(x):9.6f}"
        print(f"{i + 3:2d} {r['name']:13s} in {str(r['birth']):13s} ({f(la)}, {f(lb)}, {f(lc)})  t = 2^{_lg(r['t']):8.2f}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["show", "test"])
    ap.add_argument("--bits", type=int, default=0, help="significant bits kept (0: the exact recipe)")
    ap.add_argument("--tbits", type=int, default=None)
    ap.add_argument("--gamma", type=float, default=1.0)
    ap.add_argument("--drop", default="")
    ap.add_argument("--out", default=str(source.REPO / "build" / "recipe" / "test"))
    ap.add_argument("--all-valid", type=int, default=0)
    args = ap.parse_args(argv)
    rows = template_recipe()
    if args.bits:
        rows = simplify(rows, bits=args.bits, gamma=args.gamma, tbits=args.tbits)
    if args.drop:
        rows, _ = drop(rows, [int(x) for x in args.drop.split(",")])
    if args.command == "show":
        show(rows)
        return
    res = decide(rows, args.out, all_valid=args.all_valid)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
