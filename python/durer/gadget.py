"""Build caps from readable parts: single vertices, pockets and detectors (docs/small.md).

Usage (a test of the parts on the template):
  PYTHONPATH=python python3 -m durer.gadget rebuild [--gap 1] [--out build/gadget/all]
  PYTHONPATH=python python3 -m durer.gadget clean                  (frame and detectors from the tables below)
  PYTHONPATH=python python3 -m durer.gadget certify                (the same cap, rounded and certified)
(run from the root of the repository)

A Builder holds a stacked cap in exact rational coordinates and adds vertices one at a time. The
height of a new vertex is given by its `gap`: it is put t_max / 2^gap above the face it falls in,
where t_max is the largest prominence that keeps the cap convex (so every gap >= 1 is valid).

  pocket(apex Z, y, v)   three vertices j, k, m in the face (Z, y, v): j and k at (almost) the same
                         distance from Z, the base jk perpendicular to the direction of Z, and m at
                         the middle of the base, a little toward v. If j and k both hang from Z,
                         m can hang from neither, and only v is left.
  detector(v, T, S)      an anchor y in the face (T, S, v), with one pocket of apex T in the face
                         (T, y, v) and one pocket of apex S in the face (S, v, y). S is the sealing
                         vertex (made by `sealing`, or a vertex of the frame).

`rebuild` keeps the eight frame vertices of the template and builds all its detectors again from
this description, then asks fo_zdd whether every rooted forest overlaps in the first-order model.
This is a tool for looking for simpler or smaller caps; it is not part of the proof.
"""

import argparse
import json
from fractions import Fraction

from . import recipe, source
from .template import stacked_faces


def _sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def _add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def _mul(c, p):
    return (c * p[0], c * p[1])


def _cross(p, q):
    return p[0] * q[1] - p[1] * q[0]


def _dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def _J(p):
    return (-p[1], p[0])


def two(k):
    """2^k as a Fraction (k may be negative)."""
    return Fraction(2) ** k


class Builder:
    def __init__(self, rows=None, xy_bits=None, h_bits=None):
        """With xy_bits / h_bits every new vertex is rounded to that many binary places as soon as
        it is placed, so later vertices are placed relative to the rounded ones."""
        self.xy_bits, self.h_bits = xy_bits, h_bits
        self.rows = [dict(r) for r in (rows or [])]
        self.P, self.H = recipe.coordinates(self.rows)
        self.names = ["X", "U", "Y"] + [r["name"] for r in self.rows]
        self.faces = [tuple(f) for f in stacked_faces([r["birth"] for r in self.rows])]

    def index(self, name):
        return name if isinstance(name, int) else self.names.index(name)

    def orient(self, a, b, c):
        return _cross(_sub(b, a), _sub(c, a))

    def locate(self, p):
        """The face (a, b, c) that has p strictly inside."""
        for f in self.faces:
            a, b, c = (self.P[v] for v in f)
            if self.orient(a, b, p) > 0 and self.orient(b, c, p) > 0 and self.orient(c, a, p) > 0:
                return f
        raise ValueError("the point is on an edge or outside the cap")

    def roof(self, f, p):
        """Height at p of the plane of the roof through the face f."""
        a, b, c = (self.P[v] for v in f)
        det = self.orient(a, b, c)
        lb = self.orient(a, p, c) / det
        lc = self.orient(a, b, p) / det
        la = 1 - lb - lc
        return la * self.H[f[0]] + lb * self.H[f[1]] + lc * self.H[f[2]], (la, lb, lc)

    def tmax(self, f, p):
        """The largest prominence of a vertex at p inside f that keeps the cap convex (None if free)."""
        best = None
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]
            other = [g for g in self.faces if a in g and b in g and g != f]
            if not other:
                continue                                  # a rim edge
            d = [v for v in other[0] if v not in (a, b)][0]
            drop = self.roof(f, self.P[d])[0] - self.H[d]  # > 0 by convexity
            bound = drop * self.orient(self.P[a], self.P[b], p) / (-self.orient(self.P[a], self.P[b], self.P[d]))
            if best is None or bound < best:
                best = bound
        return best

    def add(self, name, p, gap=1, t=None, face=None):
        """Put a vertex at p. `face`, if given, is the set of corners it must fall in."""
        if self.xy_bits is not None:
            q = 1 << self.xy_bits
            p = (Fraction(round(Fraction(p[0]) * q), q), Fraction(round(Fraction(p[1]) * q), q))
        f = self.locate(p)
        if face is not None and set(f) != {self.index(x) for x in face}:
            raise ValueError(f"{name} falls in the face {[self.names[v] for v in f]}, "
                             f"not in {[self.names[self.index(x)] for x in face]}")
        base, bary = self.roof(f, p)
        if t is None:
            tm = self.tmax(f, p)
            t = Fraction(1) if tm is None else tm / two(gap)
        if self.h_bits is not None:
            q = 1 << self.h_bits
            t = Fraction(round((base + t) * q), q) - base
        k = len(self.P)
        self.rows.append({"name": name, "birth": f, "bary": bary, "t": t})
        self.P.append((Fraction(p[0]), Fraction(p[1])))
        self.H.append(base + t)
        self.names.append(name)
        a, b, c = f
        self.faces[self.faces.index(f)] = (a, b, k)
        self.faces += [(b, c, k), (c, a, k)]
        return k

    # ---- parts -----------------------------------------------------------------------------------

    def pocket(self, prefix, Z, y, v, f, beta=None, dj=20, mu=20, gaps=(8, 8, 8), bf=16):
        """Pocket of apex Z in the face (Z, y, v), at the fraction f of the way from y to Z."""
        Z, y, v = self.index(Z), self.index(y), self.index(v)
        e = _sub(self.P[Z], self.P[y])
        n = _J(e)
        if _dot(n, _sub(self.P[v], self.P[y])) < 0:
            n = _mul(-1, n)
        b0 = _add(self.P[y], _mul(f, e))
        # how far the face reaches from b0 in the direction n: the lines v-Z and y-v
        reach = None
        for a, b in ((v, Z), (y, v)):
            d = _sub(self.P[b], self.P[a])
            den = _cross(n, d)
            if den != 0:
                s = _cross(_sub(self.P[a], b0), d) / den
                if s > 0 and (reach is None or s < reach):
                    reach = s
        if beta is None:
            beta = min(reach / 2, f / two(bf))    # small against the distance f from y
        elif beta >= reach:
            raise ValueError(f"{prefix}: the base {beta} does not fit (the face reaches {reach})")
        delta = beta / two(dj)
        ell = 1 - f
        x = (beta * beta - delta * delta) / (2 * ell)       # j and k at the same distance from Z
        pj = _add(b0, _mul(delta, n))
        pk = _add(_add(b0, _mul(beta, n)), _mul(x, e))
        j = self.add(prefix + "j", pj, gap=gaps[0], face=(Z, y, v))
        k = self.add(prefix + "k", pk, gap=gaps[1], face=(v, Z, j))
        mid = _mul(Fraction(1, 2), _add(pj, pk))
        # m goes from the middle of the base toward v, by less than x / 2 along the direction of
        # Z (otherwise the angles m-j-Z and m-k-Z are no longer both acute)
        back = abs(_dot(_sub(self.P[v], mid), e) / _dot(e, e))
        step = x / (4 * back) if back > 0 else 1 / two(mu)
        pm = _add(mid, _mul(min(step, 1 / two(mu)), _sub(self.P[v], mid)))
        m = self.add(prefix + "m", pm, gap=gaps[2], face=(j, v, k))
        return j, k, m

    def sealing(self, name, v, T, w, alpha, gamma, gap=8):
        """The sealing vertex S = v + alpha (T - v) + gamma (w - v), in the face (v, T, w)."""
        v, T, w = self.index(v), self.index(T), self.index(w)
        p = _add(self.P[v], _add(_mul(alpha, _sub(self.P[T], self.P[v])), _mul(gamma, _sub(self.P[w], self.P[v]))))
        return self.add(name, p, gap=gap, face=(v, T, w))

    def detector(self, prefix, v, T, S, f, eta=None, rho=None, at=None, as_=None, gap_y=8, gaps_a=(8, 8, 8),
                 gaps_b=(8, 8, 8), names=("_y", "_gs", "_gP"), bf=16, dj=20):
        """Anchor y in the face (T, S, v), with a pocket of apex T in (T, y, v) and a pocket of
        apex S in (S, v, y), both at the fraction f ahead of y.
          eta: y = S + eta (v - S) + eta^2 (T - S)   (the anchor just behind S, as seen from v)
          rho: y = v + rho (S - v) + rho^2 (T - v)   (the anchor next to v)
          at, as_: y = v + at (T - v) + as_ (S - v)  (the anchor on the edge v-T, a little toward S)"""
        v, T, S = self.index(v), self.index(T), self.index(S)
        if at is not None:
            p = _add(self.P[v], _add(_mul(at, _sub(self.P[T], self.P[v])), _mul(as_, _sub(self.P[S], self.P[v]))))
        elif eta is not None:
            p = _add(self.P[S], _add(_mul(eta, _sub(self.P[v], self.P[S])), _mul(eta * eta, _sub(self.P[T], self.P[S]))))
        else:
            p = _add(self.P[v], _add(_mul(rho, _sub(self.P[S], self.P[v])), _mul(rho * rho, _sub(self.P[T], self.P[v]))))
        y = self.add(prefix + names[0], p, gap=gap_y, face=(T, S, v))
        B = self.pocket(prefix + names[1], S, y, v, f, gaps=gaps_b, bf=bf, dj=dj)
        A = self.pocket(prefix + names[2], T, y, v, f, gaps=gaps_a, bf=bf, dj=dj)
        return y, A, B

    def decide(self, work, **kw):
        return recipe.decide(self.rows, work, **kw)


FRAME = (3, 4, 7, 8, 11, 14, 19, 20)   # r, upper_s, upper_F_s, upper_F_v, V, lower_s, lower_F_s, lower_F_v

# The detectors of the template, as read from its coordinates (docs/small.md):
#   (name, v, T, w, alpha, gamma, eta, f)       sealing vertex made here, anchor just behind it
G_TYPE = [
    ("upper_G", "upper_s", "U", "r", two(-31), two(-40), two(-32), two(-34)),
    ("outer", "V", "Y", "U", two(-9), two(-20), two(-9), two(-20)),
    ("lower_H", "r", "Y", "lower_s", two(-25), 1 - two(-25) - two(-53), two(-25), two(-27)),
    ("lower_G", "lower_s", "V", "r", two(-30), two(-42), two(-31), two(-33)),
]
#   (name, v, S, T, rho, f)                      existing sealing vertex, anchor next to v
F_TYPE = [
    ("upper_F_1", "upper_F_s", "upper_F_v", "X", two(-10), two(-20)),
    ("upper_F_0", "upper_F_s", "upper_F_v", "U", two(-10), two(-20)),
    ("lower_F_1", "lower_F_s", "lower_F_v", "Y", two(-10), two(-20)),
    ("lower_F_0", "lower_F_s", "lower_F_v", "V", two(-10), two(-20)),
]


def frame_rows():
    """The eight frame vertices of the template, with their original places."""
    rows = recipe.template_recipe()
    out, keep = recipe.drop(rows, [k for k in range(3, len(rows) + 3) if k not in FRAME and
                                   all(c in (0, 1, 2) or c in FRAME for c in rows[k - 3]["birth"])])
    assert keep == [0, 1, 2] + list(FRAME)
    return out


def add_detectors(b, only=None, gap=8):
    for name, v, T, w, alpha, gamma, eta, f in G_TYPE:
        if only is None or name in only:
            S = b.sealing(name + "_s", v, T, w, alpha, gamma, gap=gap)
            b.detector(name, v, T, S, f, eta=eta, gap_y=gap, gaps_a=(gap,) * 3, gaps_b=(gap,) * 3)
    for name, v, S, T, rho, f in F_TYPE:
        if only is None or name in only:
            b.detector(name, v, T, S, f, rho=rho, gap_y=gap, gaps_a=(gap,) * 3, gaps_b=(gap,) * 3)
    return b


def template_order(b):
    """Points and heights of a cap built here, in the row order of the template (by names)."""
    from .template import load
    t = load("lean")

    def mine(name):
        for a, c in (("upper_F_y1", "upper_F_1_y"), ("upper_F_y0", "upper_F_0_y"), ("lower_F_y1", "lower_F_1_y"),
                     ("lower_F_y0", "lower_F_0_y"), ("upper_F_p11", "upper_F_1_gP"), ("upper_F_p10", "upper_F_1_gs"),
                     ("upper_F_p01", "upper_F_0_gs"), ("upper_F_p00", "upper_F_0_gP"), ("lower_F_p11", "lower_F_1_gP"),
                     ("lower_F_p10", "lower_F_1_gs"), ("lower_F_p01", "lower_F_0_gs"), ("lower_F_p00", "lower_F_0_gP"),
                     ("lower_H_gQ", "lower_H_gP")):
            if name.startswith(a):
                return c + name[len(a):]
        return name
    order = [0, 1, 2] + [b.index(mine(t.names[k])) for k in range(3, t.n)]
    return [b.P[i] for i in order], [b.H[i] for i in order], [tuple(x) for x in t.birth], list(t.names)


def certify(b, out, s0_log2=128):
    """Round the cap to the scales of data/template and run fo_zdd, durer.certify and durer.cover
    on it (durer.axis.certify)."""
    from . import axis
    P, H, births, names = template_order(b)
    rules = axis.from_points(P, births)
    rho = axis.ratios(P, H, births)
    return axis.certify(rules, rho, births, names, out, s0_log2=s0_log2)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["rebuild", "clean", "certify"])
    ap.add_argument("--s0-log2", type=int, default=128)
    ap.add_argument("--gap", type=int, default=1, help="the detectors' prominence is t_max / 2^gap")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    b = add_detectors(Builder(frame_rows()) if args.command == "rebuild" else clean_builder(), gap=args.gap)
    if args.command == "certify":
        out = args.out or "output/small/parts/cap71"       # relative: the certificates record the paths
        print(json.dumps(certify(b, out, s0_log2=args.s0_log2), indent=1))
        return
    out = args.out or "build/gadget/all"
    res = b.decide(out)
    res["vertices_built"] = len(b.P)
    print(json.dumps(res))



# ---- a frame with short numbers ---------------------------------------------------------------------
# Every frame vertex is  base + sum of 2^-k (corner - base);  t is its prominence.
CLEAN_FRAME = [
    # name, base, place, gap (the prominence is t_max / 2^gap; r has t = 1)
    ("r", None, (Fraction(7, 32), Fraction(7, 16)), None),
    ("upper_s", "r", [(24, "U"), (28, "X")], 4),
    ("upper_F_s", "upper_s", [(8, "X"), (13, "U")], 1),
    ("upper_F_v", "upper_F_s", [(18, "X"), (18, "U")], 1),
    ("V", "r", (Fraction(1, 16), Fraction(1, 32)), 2),
    ("lower_s", "r", [(20, "V"), (28, "Y")], 1),
    ("lower_F_s", "lower_s", [(8, "Y"), (9, "V")], 1),
    ("lower_F_v", "lower_F_s", [(17, "Y"), (17, "V")], 1),
]


def clean_builder(frame=None, original=()):
    """A Builder holding the frame. Vertices named in `original` keep the place they have in the
    template (their recipe row), the others are placed by the short description."""
    frame = CLEAN_FRAME if frame is None else frame
    orig = {r["name"]: r for r in frame_rows()}
    b = Builder()
    for name, base, spec, lt in frame:
        if name in original:
            r = orig[name]
            corners = [orig_name for orig_name in r["birth"]]
            # the birth triangle by names, in the new numbering
            tmpl = ["X", "U", "Y"] + [x["name"] for x in frame_rows()]
            tri = [b.index(tmpl[c]) for c in corners]
            p = (sum(l * b.P[v][0] for l, v in zip(r["bary"], tri)), sum(l * b.P[v][1] for l, v in zip(r["bary"], tri)))
            b.add(name, p, t=r["t"])
            continue
        if base is None:
            p = spec
        elif isinstance(spec, tuple):          # an offset from the base vertex
            p = _add(b.P[b.index(base)], spec)
        else:
            p = b.P[b.index(base)]
            for k, corner in spec:
                p = _add(p, _mul(two(-k), _sub(b.P[b.index(corner)], b.P[b.index(base)])))
        if lt is None:
            b.add(name, p, t=Fraction(1))
        else:
            b.add(name, p, gap=lt)
    return b


if __name__ == "__main__":
    main()
