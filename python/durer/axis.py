"""Readable coordinates for the template: every interior vertex by a short rule.

Usage:
  PYTHONPATH=python python3 -m durer.axis show     [--rules FILE]     the rules, as text
  PYTHONPATH=python python3 -m durer.axis check    [--rules FILE]     rebuild, exact checks, fo_zdd
  PYTHONPATH=python python3 -m durer.axis export   --rules FILE --out DIR   template.json etc.
  PYTHONPATH=python python3 -m durer.axis certify  --rules FILE --out DIR [--s0-log2 128]
                                                   export, fo_zdd, durer.certify and durer.cover

The 71-vertex template is a stacked triangulation. Here each interior vertex k is placed by one of
two rules, with exact rational numbers:

  bary   P_k = P_A + lb (P_B - P_A) + lc (P_C - P_A)          (A, B, C: the triangle k is put into)
  axis   P_k = P_A + a u + b J u,   u = P_T - P_A,  J(x, y) = (-y, x)
         (A: an earlier vertex, T: the vertex the axis points to)

and its height by the fraction rho of the largest prominence that keeps the cap convex:

  h_k = (height of the roof at P_k before k is put in) + rho_k * tmax_k .

In the template rho = 1/2 for every vertex except r (the apex, h = 1), V and upper_s. The second
vertex k of a pocket (j, k, m) is given by the axis rule from j toward the apex T of the pocket,
which keeps j and k at nearly the same distance from T whatever the other vertices do.

`from_template` reads the rules of the original template without loss (rebuilding gives the same
coordinates). The rules can then be simplified (numbers with few binary digits) and tested: the
cap is rebuilt exactly, checked to be a strictly convex stacked cap, and passed to fo_zdd, which
decides whether some rooted forest has no overlap in the first-order model (docs/small.md).

This is a tool for docs/coordinates.md; it is not part of the proof.
"""

import argparse
import json
import sys
from fractions import Fraction
from math import floor, log2
from pathlib import Path

from . import recipe, source
from .template import Template, load, stacked_faces

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)        # the exact tables of fo.write_table can be long

XY_BITS, H_BITS = source.XY_BITS, source.H_BITS
POCKETS = [(23 + 3 * i, 24 + 3 * i, 25 + 3 * i) for i in range(16)]   # (j, k, m)
RIM = [(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))]


def _lg(x):
    x = abs(Fraction(x))
    return log2(x.numerator) - log2(x.denominator)


def _orient(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


# ---- the original template as exact rules ----------------------------------------------------------

def original():
    """(names, births, plan points, heights) of the template; heights in units of the apex."""
    t = load("lean")
    P = [(Fraction(r[0], 1 << XY_BITS), Fraction(r[1], 1 << XY_BITS)) for r in t.rows]
    unit = Fraction(t.rows[3][2])
    H = [Fraction(r[2]) / unit for r in t.rows]
    names = ["X", "U", "Y"] + list(t.names[3:])
    return names, [tuple(b) for b in t.birth], P, H


def pocket_roles(births):
    """For every pocket (j, k, m): the vertex v next to m and the apex T."""
    roles = {}
    for j, k, m in POCKETS:
        bm, bk = set(births[m - 3]), set(births[k - 3])
        if not {j, k} <= bm or j not in bk:
            raise ValueError(f"rows {j}, {k}, {m} are not a pocket")
        (v,) = bm - {j, k}
        (T,) = bk - {j, v}
        roles[k] = (j, T, v)
    return roles


def from_points(P, births):
    """Exact rules of the given points: axis rules for the second vertices of the pockets, bary
    rules (anchored at the corner with the largest weight) for all others."""
    roles = pocket_roles(births)
    rules = []
    for k in range(3, len(P)):
        a, b, c = births[k - 3]
        if k in roles:
            j, T, _ = roles[k]
            ux, uy = P[T][0] - P[j][0], P[T][1] - P[j][1]
            n2 = ux * ux + uy * uy
            dx, dy = P[k][0] - P[j][0], P[k][1] - P[j][1]
            rules.append({"kind": "axis", "A": j, "T": T, "a": (dx * ux + dy * uy) / n2, "b": (-dx * uy + dy * ux) / n2})
            continue
        det = _orient(P[a], P[b], P[c])
        lam = {a: None, b: _orient(P[a], P[k], P[c]) / det, c: _orient(P[a], P[b], P[k]) / det}
        lam[a] = 1 - lam[b] - lam[c]
        A = max(lam, key=lambda v: lam[v])
        B, C = [v for v in (a, b, c) if v != A]
        rules.append({"kind": "bary", "A": A, "B": B, "C": C, "lb": lam[B], "lc": lam[C]})
    return rules


class Stack:
    """The stacked cap while it is built: plan points, heights, and the face on each side of each edge."""

    def __init__(self):
        self.P = list(RIM)
        self.H = [Fraction(0)] * 3
        self.opp = {}
        self._face(0, 1, 2)

    def _face(self, a, b, c):
        for u, v, w in ((a, b, c), (b, c, a), (c, a, b)):
            self.opp[(u, v)] = w

    def roof(self, a, b, c, p):
        det = _orient(self.P[a], self.P[b], self.P[c])
        lb = _orient(self.P[a], p, self.P[c]) / det
        lc = _orient(self.P[a], self.P[b], p) / det
        return (1 - lb - lc) * self.H[a] + lb * self.H[b] + lc * self.H[c], (1 - lb - lc, lb, lc)

    def tmax(self, a, b, c, p):
        """The supremum of the prominences of a vertex at p in the face (a, b, c) for which the cap
        stays convex along the three edges of the face (None if all three are rim edges)."""
        best = None
        for u, v in ((a, b), (b, c), (c, a)):
            d = self.opp.get((v, u))
            if d is None:
                continue
            gap = self.roof(a, b, c, self.P[d])[0] - self.H[d]
            bound = gap * _orient(self.P[u], self.P[v], p) / (-_orient(self.P[u], self.P[v], self.P[d]))
            best = bound if best is None else min(best, bound)
        return best

    def add(self, birth, p, rho=None, t=None):
        a, b, c = birth
        if (a, b) not in self.opp or self.opp[(a, b)] != c:
            raise ValueError(f"{birth} is not a face when vertex {len(self.P)} is put in")
        base, lam = self.roof(a, b, c, p)
        if min(lam) <= 0:
            raise ValueError(f"vertex {len(self.P)} is not inside its triangle {birth}")
        if t is None:
            tm = self.tmax(a, b, c, p)
            t = rho if tm is None else rho * tm
        k = len(self.P)
        self.P.append(p)
        self.H.append(base + t)
        for f in ((a, b, k), (b, c, k), (c, a, k)):
            self._face(*f)
        return lam, t


def ratios(P, H, births):
    """rho_k = (prominence of k) / (largest prominence that keeps the cap convex); the apex gets its height."""
    s = Stack()
    out = []
    for k in range(3, len(P)):
        a, b, c = births[k - 3]
        base, _ = s.roof(a, b, c, P[k])
        tm = s.tmax(a, b, c, P[k])
        t = H[k] - base
        out.append(t if tm is None else t / tm)
        s.add(births[k - 3], P[k], t=t)
    return out


def place(rule, P):
    if rule["kind"] == "axis":
        A, T = P[rule["A"]], P[rule["T"]]
        ux, uy = T[0] - A[0], T[1] - A[1]
        return (A[0] + rule["a"] * ux - rule["b"] * uy, A[1] + rule["a"] * uy + rule["b"] * ux)
    A, B, C = P[rule["A"]], P[rule["B"]], P[rule["C"]]
    return (A[0] + rule["lb"] * (B[0] - A[0]) + rule["lc"] * (C[0] - A[0]),
            A[1] + rule["lb"] * (B[1] - A[1]) + rule["lc"] * (C[1] - A[1]))


def build(rules, rho, births, xy_bits=None, h_bits=None):
    """Plan points and heights of the rules. With xy_bits / h_bits every coordinate is rounded to
    that many binary places as soon as it is computed (later vertices use the rounded values)."""
    s = Stack()
    rows = []
    for i, rule in enumerate(rules):
        p = place(rule, s.P)
        if xy_bits is not None:
            p = (Fraction(round(p[0] * (1 << xy_bits)), 1 << xy_bits), Fraction(round(p[1] * (1 << xy_bits)), 1 << xy_bits))
        lam, t = s.add(births[i], p, rho=rho[i])
        if h_bits is not None:
            h = Fraction(round(s.H[-1] * (1 << h_bits)), 1 << h_bits)
            t += h - s.H[-1]
            s.H[-1] = h
        rows.append({"birth": births[i], "bary": lam, "t": t})
    return s.P, s.H, rows


def recipe_rows(rules, rho, births, names, **kw):
    P, H, rows = build(rules, rho, births, **kw)
    for i, r in enumerate(rows):
        r["name"] = names[i + 3]
    return rows


def decide(rules, rho, births, names, work, **kw):
    """fo_zdd on the cap of the rules (see recipe.decide); "convex": False if it is not a strictly
    convex stacked cap with the same faces."""
    bits = {k: kw.pop(k) for k in ("xy_bits", "h_bits") if k in kw}
    try:
        rows = recipe_rows(rules, rho, births, names, **bits)
    except ValueError as e:
        return {"convex": False, "reason": str(e), "all_overlap": False}
    res = recipe.decide(rows, work, **kw)
    res["all_overlap"] = bool(res.get("convex") and res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0)
    return res


# ---- numbers with few binary digits ------------------------------------------------------------------

def naf(x):
    """A dyadic rational as a list of (sign, exponent), exponents decreasing (non-adjacent form)."""
    x = Fraction(x)
    if x.denominator & (x.denominator - 1):
        raise ValueError("not a dyadic rational")
    shift = x.denominator.bit_length() - 1
    n, out, i = x.numerator, [], 0
    sign = 1
    if n < 0:
        n, sign = -n, -1
    while n:
        if n & 1:
            d = 2 - (n & 3)
            out.append((sign * d, i - shift))
            n -= d
        n >>= 1
        i += 1
    return out[::-1]


def terms(x):
    return len(naf(x))


def text(x):
    """A dyadic rational as a sum of powers of two."""
    if x == 0:
        return "0"
    parts = []
    for s, e in naf(x):
        p = "1" if e == 0 else f"2^{e}"
        parts.append(("+ " if s > 0 else "- ") + p)
    out = " ".join(parts)
    return out[2:] if out.startswith("+ ") else "-" + out[2:]


def round_terms(x, n):
    """x rounded to a dyadic rational with at most n nonzero digits in non-adjacent form
    (greedy: the nearest power of two, then the nearest for the rest, and so on)."""
    x = Fraction(x)
    out = Fraction(0)
    for _ in range(n):
        r = x - out
        if r == 0:
            break
        e = floor(_lg(r))
        lo, hi = Fraction(2) ** e, Fraction(2) ** (e + 1)
        p = lo if abs(abs(r) - lo) <= abs(hi - abs(r)) else hi
        out += p if r > 0 else -p
    return out


def round_mantissa(x, bits):
    """x rounded to `bits` significant binary digits."""
    x = Fraction(x)
    if x == 0:
        return x
    e = floor(_lg(x))
    step = Fraction(2) ** (e - bits + 1)
    return round(x / step) * step


# ---- files ---------------------------------------------------------------------------------------------

def dump(path, names, births, rules, rho, note=""):
    def fr(x):
        x = Fraction(x)
        return f"{x.numerator}/{x.denominator}"
    out = {"note": note, "names": names, "births": [list(b) for b in births], "rules": [], "rho": [fr(x) for x in rho]}
    for r in rules:
        out["rules"].append({k: (fr(v) if isinstance(v, Fraction) else v) for k, v in r.items()})
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(out, indent=1) + "\n")


def read(path):
    d = json.loads(Path(path).read_text())
    rules = []
    for r in d["rules"]:
        rules.append({k: (Fraction(v) if isinstance(v, str) and "/" in v else v) for k, v in r.items()})
    for r in rules:
        r["kind"] = str(r["kind"])
    return d["names"], [tuple(b) for b in d["births"]], rules, [Fraction(x) for x in d["rho"]]


def from_template():
    names, births, P, H = original()
    rules = from_points(P, births)
    rho = ratios(P, H, births)
    return names, births, rules, rho, P, H


def to_template(rules, rho, births, names, xy_bits=XY_BITS, h_bits=H_BITS):
    """The cap as a Template with integer coordinates on the scales of data/template (X, Y in
    units of 2^-168, H in units of 2^-296 with the apex at 2^296): the coordinates of the rules,
    rounded to these scales."""
    P, H, _ = build(rules, rho, births, xy_bits=xy_bits, h_bits=h_bits)
    ints = [(int(p[0] * (1 << xy_bits)), int(p[1] * (1 << xy_bits)), int(h * (1 << h_bits))) for p, h in zip(P, H)]
    return Template(ints, stacked_faces(births), names=list(names), birth=births)


def certify(rules, rho, births, names, out, s0_log2=128, run_cover=True):
    """The whole check of a cap given by rules, on its rounded coordinates:
      1. same faces and edge numbering as the template, strictly convex (exact);
      2. fo_zdd: no rooted forest without a first-order overlap, with the clauses it used;
      3. durer.certify: these clauses hold for all 0 < s <= 2^-s0_log2 (interval arithmetic);
      4. durer.cover: the clauses leave no rooted forest (exact count by the ZDD).
    Returns a summary dict."""
    import contextlib
    import io
    import subprocess

    from . import export_template
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    t = to_template(rules, rho, births, names)
    t0 = load("lean")
    from .template import canonical_cycle
    summary = {"same_faces": {canonical_cycle(f) for f in t.faces} == {canonical_cycle(f) for f in t0.faces},
               "same_edge_numbering": t.edges == t0.edges}
    with contextlib.redirect_stdout(io.StringIO()):
        export_template.export(t, out / "cap")
    res = decide(rules, rho, births, names, out / "fo_zdd", xy_bits=XY_BITS, h_bits=H_BITS)
    summary["fo_zdd"] = {k: res.get(k) for k in ("convex", "rooted_forests", "remaining", "nonoverlapping_found",
                                                  "clauses", "paths", "rounds", "seconds", "all_overlap")}
    if not res.get("all_overlap"):
        return summary
    import os
    env = dict(os.environ, PYTHONPATH=str(source.REPO / "python"))
    cert = out / f"certificate_K{s0_log2}.json"
    p = subprocess.run([sys.executable, "-m", "durer.certify", "--template-json", str(out / "cap" / "template.json"),
                        "--leaves", str(out / "fo_zdd" / "clauses.jsonl"), "--seeds", str(out / "fo_zdd" / "paths.jsonl"),
                        "--s0-log2", str(s0_log2), "--out", str(cert)], cwd=source.REPO, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    summary["certify"] = {"s0_log2": -s0_log2, "exit": p.returncode, "lines": p.stdout.strip().splitlines()[-2:]}
    if p.returncode == 0 and run_cover:
        p = subprocess.run([sys.executable, "-m", "durer.cover", "--leaves", str(out / "fo_zdd" / "clauses.jsonl"),
                            "--seeds", str(out / "fo_zdd" / "paths.jsonl"), "--work", str(out / "cover"),
                            "--out", str(out / "cover.json")], cwd=source.REPO, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        cov = json.loads((out / "cover.json").read_text()) if (out / "cover.json").exists() else {}
        summary["cover"] = {"exit": p.returncode, "remaining": cov.get("remaining"), "covered": cov.get("covered"),
                            "leaves": cov.get("leaves"), "seed_edge_sets": cov.get("seed_edge_sets")}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def _num(x):
    """A short dyadic number as a sum of powers of two, anything else as mantissa * 2^e (rounded)."""
    x = Fraction(x)
    if not (x.denominator & (x.denominator - 1)) and len(naf(x)) <= 6:
        return text(x)
    e = floor(_lg(x))
    return f"~{float(x / Fraction(2) ** e):.6f}*2^{e}"


def show(names, births, rules, rho):
    for i, r in enumerate(rules):
        k = i + 3
        if r["kind"] == "axis":
            body = f"{names[r['A']]} + ({_num(r['a'])}) u + ({_num(r['b'])}) Ju,  u = {names[r['T']]} - {names[r['A']]}"
        else:
            body = (f"{names[r['A']]} + ({_num(r['lb'])}) ({names[r['B']]} - {names[r['A']]})"
                    f" + ({_num(r['lc'])}) ({names[r['C']]} - {names[r['A']]})")
        rr = rho[i]
        rtxt = _num(rr) if not (rr.denominator & (rr.denominator - 1)) else f"~{float(rr):.6f}"
        print(f"{k:2d} {names[k]:13s} in {tuple(names[v] for v in births[i])}:  {body};  rho = {rtxt}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["show", "check", "export", "certify"])
    ap.add_argument("--s0-log2", type=int, default=128)
    ap.add_argument("--rules", default=None, help="rules file (default: the exact rules of the template)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-round", action="store_true", help="check the exact coordinates of the rules, not the rounded ones")
    args = ap.parse_args(argv)
    if args.rules:
        names, births, rules, rho = read(args.rules)
    else:
        names, births, rules, rho, P0, H0 = from_template()
        P, H, _ = build(rules, rho, births)
        assert P == P0 and H == H0, "the exact rules do not rebuild the template"
    if args.command == "show":
        show(names, births, rules, rho)
        return
    if args.command == "check":
        work = args.out or str(source.REPO / "build" / "axis" / "check")
        bits = {} if args.no_round else {"xy_bits": XY_BITS, "h_bits": H_BITS}
        print(json.dumps(decide(rules, rho, births, names, work, **bits)))
        return
    if args.command == "certify":
        print(json.dumps(certify(rules, rho, births, names, args.out, s0_log2=args.s0_log2), indent=1))
        return
    from . import export_template
    t = to_template(rules, rho, births, names)
    export_template.export(t, Path(args.out))


if __name__ == "__main__":
    main()
