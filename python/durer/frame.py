"""The frame game: the frame of a cap as a real (small) cap, its detectors as rules.

Usage:
  PYTHONPATH=python python3 -m durer.frame template        (the frame of the parts cap, docs/coordinates.md 6)

A detector (an anchor with two pockets, docs/small.md 3) is light and local: seen from the vertex v
it watches, all its vertices lie in one direction g. In the first-order model it can be attached
without overlap exactly when v accepts a negligible leaf in the direction g, that is, unless every
cut edge at v (the parent edge and the edges to the children) lies strictly within 90 degrees of g
on one and the same side. It is also a door: v can leave through it, and a heavy branch can come
in through its anchor; in both cases it is open (docs/small.md 6, rules 2 and 3).

So a cap made of a frame and detectors can be studied on the frame alone:
  * the frame vertices and the sealing vertices form a small cap; its rooted forests are listed and
    tested exactly (durer.fo), with all the weights and positions as they are;
  * a forest is killed by a detector (v, g) if it is not open and the cuts of v all lie strictly
    within 90 degrees of g on one side (Frame.killed has the details);
  * the cap has the property (every rooted forest overlaps) when every forest of the frame that has
    no first-order overlap is killed by some detector.
This is a model of the full cap, not a proof about it and not a decision: twice a design passed
here and failed as a real cap (docs/small.md 8). A design found here has to be built (durer.gadget,
durer.unit) and decided by fo_zdd, then certified.
"""

import argparse
import json
from fractions import Fraction

from . import fo, gadget, recipe


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


class Frame:
    def __init__(self, builder):
        """builder: a durer.gadget.Builder holding the frame and sealing vertices."""
        self.b = builder
        self.names = list(builder.names)
        self.cap = recipe.to_cap(builder.rows)
        self.P = self.cap.P
        self.n = self.cap.n
        _, self.nodes, stopped, self.forests = self.cap.nonoverlapping(collect=True)
        if stopped:
            raise RuntimeError("the search of the frame forests was cut short")

    def index(self, name):
        return name if isinstance(name, int) else self.names.index(name)

    def ray(self, v, u):
        return (self.P[u][0] - self.P[v][0], self.P[u][1] - self.P[v][1])

    def cuts(self, par, v):
        """Rays of the cut edges at v: to the parent and to the children."""
        out = [self.ray(v, par[v])]
        out += [self.ray(v, u) for u in range(3, self.n) if par[u] == v]
        return out

    def rejected(self, g, cuts):
        """All cuts strictly within 90 degrees of g, on one side."""
        return self._rejected(g, cuts, 0)

    def killed(self, par, detectors):
        """Name of a detector that is dead in this forest, or None.
        detectors: list of (name, v, toward, opener) or (name, v, toward, opener, side): the
        detector watches v in the direction of the vertex `toward`; it is opened when v leaves
        through it (the parent of v is `opener`). Detectors of the same vertex are taken in the
        given order (heavier first); one that is accepted, and not opened, counts as a cut for the
        later ones.

        `side` is the far apex of the pockets; the pockets lie a little to that side of the edge
        from v to `toward`. It is used in three cases seen on real caps (tools/small/lab.py):
          * `toward` hangs from v and carries other frame vertices: the branch may as well come in
            through the anchor of the detector, so the detector is open;
          * `toward` hangs from v alone: its edge is a cut on the side away from `side`;
          * two detectors of v share `toward` (one on each side of the edge) and v leaves through
            `toward`: v went through one of them, and its parent edge is a cut for the other one,
            on the side away from that one's `side`. The forest is killed only if this kills
            whichever of them v went through."""
        if len(par) != self.n:
            raise ValueError("a parent for every vertex is needed")
        has_child = [False] * self.n
        for u in range(3, self.n):
            has_child[par[u]] = True
        dets = []
        for d in detectors:
            name, v, toward, opener = d[:4]
            side = d[4] if len(d) > 4 else None
            dets.append((name, self.index(v), self.index(toward), None if opener is None else self.index(opener),
                         None if side is None else self.index(side)))

        def run(through):
            """through: {v: index of the detector v left through} for the shared openers."""
            extra = {}
            for i, (name, v, toward, opener, side) in enumerate(dets):
                g = self.ray(v, toward)
                cuts = self.cuts(par, v) + extra.get(v, [])
                tie = 0                                    # the side on which a cut along g is counted
                if side is not None:
                    tie = -1 if _cross(g, self.ray(v, side)) > 0 else 1
                if opener is not None and par[v] == opener:
                    if through.get(v, i) == i:
                        continue                           # v left through this detector
                elif side is not None and par[toward] == v and has_child[toward]:
                    continue                               # a branch comes in through the detector
                if self._rejected(g, cuts, tie):
                    return name
                if not (opener is not None and par[v] == opener):
                    extra.setdefault(v, []).append(g)
            return None

        shared = {}
        for i, (name, v, toward, opener, side) in enumerate(dets):
            if opener is not None and par[v] == opener and side is not None:
                shared.setdefault(v, []).append(i)
        choices = [{}]
        for v, idx in shared.items():
            if len(idx) > 1:
                choices = [{**c, v: i} for c in choices for i in idx]
        result = None
        for c in choices:
            result = run(c)
            if result is None:
                return None
        return result

    def _rejected(self, g, cuts, tie):
        """All cuts strictly within 90 degrees of g on one side; a cut along g counts as lying on
        the side `tie` (+1 counterclockwise, -1 clockwise, 0: it is on neither side)."""
        def side_of(c):
            x = _cross(g, c)
            if x == 0 and _dot(g, c) > 0:
                return tie
            return 1 if x > 0 else -1 if x < 0 else 0
        if not all(_dot(g, c) > 0 for c in cuts):
            return False
        sides = {side_of(c) for c in cuts}
        return sides == {1} or sides == {-1}

    def alive(self, detectors):
        return [par for par in self.forests if self.killed(par, detectors) is None]

    def describe(self, par, only=None):
        return "; ".join(f"{self.names[v]}->{self.names[par[v]]}" for v in range(3, self.n)
                         if only is None or self.names[v] in only)


def write_design(builder, detectors, path):
    """The frame as a file for `fo_search frame` (double precision): vertices, then the detectors."""
    names = builder.names
    lines = [f"{float(p[0])!r} {float(p[1])!r} {float(h)!r}" for p, h in zip(builder.P, builder.H)]
    for name, v, toward, opener in detectors:
        lines.append(f"D {names.index(v)} {names.index(toward)} {names.index(opener) if opener is not None else -1}")
    open(path, "w").write("# " + " ".join(names) + "\n" + "\n".join(lines) + "\n")


def template_frame(seal=True):
    """The frame of the parts cap with the four sealing vertices of its G detectors."""
    b = gadget.clean_builder()
    if seal:
        for name, v, T, w, alpha, gamma, eta, f in gadget.G_TYPE:
            b.sealing(name + "_s", v, T, w, alpha, gamma, gap=1)
    return b


TEMPLATE_DETECTORS = [
    # name, watched vertex, direction (toward this vertex), opener
    ("upper_G", "upper_s", "upper_G_s", "upper_G_s"),
    ("outer", "V", "outer_s", "outer_s"),
    ("lower_H", "r", "lower_H_s", "lower_H_s"),
    ("lower_G", "lower_s", "lower_G_s", "lower_G_s"),
    ("upper_F_X", "upper_F_s", "X", "X"),
    ("upper_F_U", "upper_F_s", "U", "U"),
    ("lower_F_Y", "lower_F_s", "Y", "Y"),
    ("lower_F_V", "lower_F_s", "V", "V"),
]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["template"])
    ap.add_argument("--show", type=int, default=10)
    args = ap.parse_args(argv)
    fr = Frame(template_frame())
    print(f"frame: {fr.n - 3} interior vertices, {fr.cap.forest_count()} rooted forests, "
          f"{len(fr.forests)} without a first-order overlap ({fr.nodes} search nodes)")
    al = fr.alive(TEMPLATE_DETECTORS)
    print(f"alive with the 8 detectors: {len(al)}")
    for par in al[:args.show]:
        print("  ", fr.describe(par))
    kills = {}
    for par in fr.forests:
        k = fr.killed(par, TEMPLATE_DETECTORS)
        kills[k] = kills.get(k, 0) + 1
    print("first dead detector:", json.dumps(kills))
    for skip in [d[0] for d in TEMPLATE_DETECTORS]:
        rest = [d for d in TEMPLATE_DETECTORS if d[0] != skip]
        print(f"without {skip}: {len(fr.alive(rest))} alive")


def frame_from_exponents(p, seal=True):
    """The frame (and sealing vertices) of a parts cap given by the exponents of
    tools/small/descend.py (for example output/small/shallow/exponents.json)."""
    from .gadget import CLEAN_FRAME, clean_builder, two
    F = {f[0]: f for f in CLEAN_FRAME}
    frm = [F["r"],
           ("upper_s", "r", [(p["us"], "U"), (p["us"] + p["us_x"], "X")], p.get("g_us", 4)),
           ("upper_F_s", "upper_s", [(p["uF"], "X"), (p["uF"] + p["uF_u"], "U")], p.get("g_uF", 1)),
           ("upper_F_v", "upper_F_s", [(p["uFv"], "X"), (p["uFv"], "U")], 1),
           F["V"],
           ("lower_s", "r", [(p["ls"], "V"), (p["ls"] + p["ls_y"], "Y")], p.get("g_ls", 1)),
           ("lower_F_s", "lower_s", [(p["lF"], "Y"), (p["lF"] + p["lF_v"], "V")], p.get("g_lF", 1)),
           ("lower_F_v", "lower_F_s", [(p["lFv"], "Y"), (p["lFv"], "V")], 1)]
    b = clean_builder(frame=frm)
    if seal:
        for name, v, T, w, key in (("upper_G", "upper_s", "U", "r", "uG"), ("outer", "V", "Y", "U", "ou"),
                                   ("lower_H", "r", "Y", "lower_s", "lH"), ("lower_G", "lower_s", "V", "r", "lG")):
            a = p[key + "_a"]
            gamma = 1 - two(-a) - two(-p[key + "_g"]) if key == "lH" else two(-(a + p[key + "_g"]))
            b.sealing(name + "_s", v, T, w, two(-a), gamma, gap=1)
    return b


def _dec(x, digits=70):
    x = Fraction(x)
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    num, den = abs(x.numerator), x.denominator
    e = int((num.bit_length() - den.bit_length()) * 0.30103)
    shift = digits + 2 - e
    mant = num * 10 ** shift // den if shift >= 0 else num // (den * 10 ** (-shift))
    return f"{sign}{mant}e{-shift}"


def write_frame_file(points, seals, detectors, path):
    """A design for `fo_frame` (cpp/fo_search/src/frame.cpp).
      points:    (name, base name or None, (dx, dy), rho)       in stacking order
      seals:     (name, v, T, w, alpha, gamma, rho)             after the points
      detectors: (name, v, toward, opener or None)"""
    names = ["X", "U", "Y"] + [p[0] for p in points] + [s[0] for s in seals]
    idx = {n: i for i, n in enumerate(names)}
    lines = []
    for name, base, (dx, dy), rho in points:
        lines.append(f"P {name} {idx[base] if base is not None else -1} {_dec(dx)} {_dec(dy)} {float(rho)!r}")
    for name, v, T, w, alpha, gamma, rho in seals:
        lines.append(f"S {name} {idx[v]} {idx[T]} {idx[w]} {float(alpha)!r} {float(gamma)!r} {float(rho)!r}")
    for name, v, toward, opener in detectors:
        lines.append(f"D {idx[v]} {idx[toward]} {idx[opener] if opener is not None else -1}")
    open(path, "w").write("\n".join(lines) + "\n")
    return names


def exponents_design(p):
    """points and seals of the parts cap given by exponents (tools/small/descend.py)."""
    from .gadget import two
    X, U, Y = (Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))
    r = (Fraction(7, 32), Fraction(7, 16))
    V = (r[0] + Fraction(1, 16), r[1] + Fraction(1, 32))

    def off(base, terms):
        return (sum(two(-k) * (c[0] - base[0]) for k, c in terms), sum(two(-k) * (c[1] - base[1]) for k, c in terms))

    def add(a, b):
        return (a[0] + b[0], a[1] + b[1])
    o_us = off(r, [(p["us"], U), (p["us"] + p["us_x"], X)]); us = add(r, o_us)
    o_uF = off(us, [(p["uF"], X), (p["uF"] + p["uF_u"], U)]); uF = add(us, o_uF)
    o_uFv = off(uF, [(p["uFv"], X), (p["uFv"], U)])
    o_ls = off(r, [(p["ls"], V), (p["ls"] + p["ls_y"], Y)]); ls = add(r, o_ls)
    o_lF = off(ls, [(p["lF"], Y), (p["lF"] + p["lF_v"], V)]); lF = add(ls, o_lF)
    o_lFv = off(lF, [(p["lFv"], Y), (p["lFv"], V)])
    points = [("r", None, r, 1), ("upper_s", "r", o_us, Fraction(1, 2 ** p.get("g_us", 4))),
              ("upper_F_s", "upper_s", o_uF, Fraction(1, 2)), ("upper_F_v", "upper_F_s", o_uFv, Fraction(1, 2)),
              ("V", "r", (Fraction(1, 16), Fraction(1, 32)), Fraction(1, 4)),
              ("lower_s", "r", o_ls, Fraction(1, 2 ** p.get("g_ls", 1))),
              ("lower_F_s", "lower_s", o_lF, Fraction(1, 2)), ("lower_F_v", "lower_F_s", o_lFv, Fraction(1, 2))]
    seals = []
    for name, v, T, w, key in (("upper_G_s", "upper_s", "U", "r", "uG"), ("outer_s", "V", "Y", "U", "ou"),
                               ("lower_H_s", "r", "Y", "lower_s", "lH"), ("lower_G_s", "lower_s", "V", "r", "lG")):
        a = p[key + "_a"]
        gamma = 1 - two(-a) - two(-p[key + "_g"]) if key == "lH" else two(-(a + p[key + "_g"]))
        seals.append((name, v, T, w, two(-a), gamma, Fraction(1, 2)))
    return points, seals


if __name__ == "__main__":
    main()
