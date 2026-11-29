"""Certify overlapping paths with interval arithmetic (rigorous at a fixed squeeze s = 2^-K).

Usage:
  PYTHONPATH=python python3 -m durer.interval_check <paths.jsonl> --squeeze-log2 K
        [--digits D] [--template-json T] [--out result.json]

Every quantity is an interval [lo, hi] of Decimals with outward rounding (lo rounded down, hi
rounded up), so the true value always lies inside. Each path is unfolded by 3D hinge rotations
(as in durer.verify_paths), and the end faces A and B are certified to overlap when, for each of
the six edge lines of the two triangles, some vertex of the other triangle has an orientation
interval strictly above 0. For convex polygons, interiors are disjoint exactly when some edge line
separates them, so this proves that the interiors intersect. A path whose intervals are too wide
is reported as not certified (nothing is claimed for it).

The vertex coordinates are exact dyadic rationals and are entered exactly.
"""

import argparse
import json
from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal
from pathlib import Path

from .template import load


class IV:
    __slots__ = ("lo", "hi")
    DOWN = None
    UP = None

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi

    def __add__(self, o):
        return IV(IV.DOWN.add(self.lo, o.lo), IV.UP.add(self.hi, o.hi))

    def __sub__(self, o):
        return IV(IV.DOWN.subtract(self.lo, o.hi), IV.UP.subtract(self.hi, o.lo))

    def __neg__(self):
        return IV(-self.hi, -self.lo)

    def __mul__(self, o):
        cand_lo = [IV.DOWN.multiply(a, b) for a in (self.lo, self.hi) for b in (o.lo, o.hi)]
        cand_hi = [IV.UP.multiply(a, b) for a in (self.lo, self.hi) for b in (o.lo, o.hi)]
        return IV(min(cand_lo), max(cand_hi))

    def recip(self):
        if self.lo <= 0 <= self.hi:
            raise ZeroDivisionError("interval contains 0")
        return IV(IV.DOWN.divide(1, self.hi), IV.UP.divide(1, self.lo))

    def __truediv__(self, o):
        return self * o.recip()

    def sqrt(self):
        lo = self.lo if self.lo > 0 else Decimal(0)
        return IV(IV.DOWN.sqrt(lo), IV.UP.sqrt(self.hi))

    def pos(self):
        return self.lo > 0


def v_sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_scale(a, s):
    return tuple(x * s for x in a)


def v_unit(a):
    return v_scale(a, v_dot(a, a).sqrt().recip())


def mat_vec(M, x):
    return tuple(M[i][0] * x[0] + M[i][1] * x[1] + M[i][2] * x[2] for i in range(3))


def mat_mul(A, B):
    return tuple(tuple(A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j] for j in range(3))
                 for i in range(3))


def rotation(axis, c, s):
    x, y, z = axis
    one = IV(Decimal(1))
    t = one - c
    return ((c + x * x * t, x * y * t - z * s, x * z * t + y * s),
            (y * x * t + z * s, c + y * y * t, y * z * t - x * s),
            (z * x * t - y * s, z * y * t + x * s, c + z * z * t))


class IntervalUnfolder:
    def __init__(self, t, K, digits):
        IV.DOWN = Context(prec=digits, rounding=ROUND_FLOOR)
        IV.UP = Context(prec=digits, rounding=ROUND_CEILING)
        self.t = t
        self.P = []
        for X, Y, H in t.rows:
            # num / 2^e enclosed by rounding the quotient down and up (2^e itself is computed
            # exactly in a context with enough digits)
            vals = []
            for num, e in ((X, 168), (Y, 168), (-H, 312 + K)):
                two_e = Context(prec=int(e * 0.302) + 20).power(Decimal(2), e)
                if two_e != Decimal(2 ** e):
                    raise ValueError("2^e not exact")
                vals.append(IV(IV.DOWN.divide(Decimal(num), two_e), IV.UP.divide(Decimal(num), two_e)))
            self.P.append(tuple(vals))
        self.normal = [v_unit(v_cross(v_sub(self.P[b], self.P[a]), v_sub(self.P[c], self.P[a])))
                       for a, b, c in t.faces]

    def end_faces(self, ids):
        P, F = self.P, self.t.faces
        one, zero = IV(Decimal(1)), IV(Decimal(0))
        A = ((one, zero, zero), (zero, one, zero), (zero, zero, one))
        tr = (zero, zero, zero)
        for prev, cur in zip(ids, ids[1:]):
            u, v = [w for w in F[prev] if w in F[cur]]
            axis = v_unit(v_sub(P[v], P[u]))
            c = v_dot(self.normal[cur], self.normal[prev])
            s = v_dot(v_cross(self.normal[cur], self.normal[prev]), axis)
            R = rotation(axis, c, s)
            shift = v_sub(P[u], mat_vec(R, P[u]))
            tr = tuple(a + b for a, b in zip(mat_vec(A, shift), tr))
            A = mat_mul(A, R)
        f0, fk = ids[0], ids[-1]
        a0, b0, _ = F[f0]
        e1 = v_unit(v_sub(P[b0], P[a0]))
        e2 = v_cross(self.normal[f0], e1)

        def to2d(x):
            d = v_sub(x, P[a0])
            return (v_dot(d, e1), v_dot(d, e2))

        tri0 = [to2d(P[w]) for w in F[f0]]
        trik = [to2d(tuple(a + b for a, b in zip(mat_vec(A, P[w]), tr))) for w in F[fk]]
        return tri0, trik


def certified_overlap(T, S):
    """True when every edge line of either triangle has a vertex of the other strictly inside."""
    for X, Y in ((T, S), (S, T)):
        for k in range(3):
            p, q = X[k], X[(k + 1) % 3]
            ux, uy = q[0] - p[0], q[1] - p[1]
            if not any((ux * (b[1] - p[1]) - uy * (b[0] - p[0])).pos() for b in Y):
                return False
    return True


_WORKER = {}


def _init_worker(template_json, K, digits):
    if template_json:
        from .template import load_json
        t = load_json(template_json)
    else:
        t = load("lean")
    _WORKER["unf"] = IntervalUnfolder(t, K, digits)


def _check_one(ids):
    tri0, trik = _WORKER["unf"].end_faces(ids)
    return certified_overlap(tri0, trik)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", type=Path)
    ap.add_argument("--squeeze-log2", type=int, required=True)
    ap.add_argument("--digits", type=int, default=None)
    ap.add_argument("--template-json", type=Path, default=None)
    ap.add_argument("--workers", type=int, default=1, help="processes (each path is checked independently)")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)
    K = args.squeeze_log2
    # the overlap depth is about s^2 relative to the coordinates, so about 2K bits are needed
    digits = args.digits or (int((312 + 2 * K) * 0.302) + 400)
    recs = [json.loads(l) for l in args.paths.read_text().splitlines() if l.strip()]
    paths = [[f["face_id"] for f in r["faces"]] for r in recs]
    tj = str(args.template_json) if args.template_json else None
    if args.workers > 1:
        from multiprocessing import Pool
        with Pool(args.workers, initializer=_init_worker, initargs=(tj, K, digits)) as pool:
            verdicts = pool.map(_check_one, paths, chunksize=1)
    else:
        _init_worker(tj, K, digits)
        verdicts = [_check_one(ids) for ids in paths]
    ok = sum(1 for v in verdicts if v)
    failed = [[ids[0], ids[-1], len(ids)] for ids, v in zip(paths, verdicts) if not v]
    out = {"paths_file": str(args.paths), "squeeze_log2": -K, "digits": digits, "paths": len(recs),
           "certified": ok, "not_certified": len(failed), "not_certified_examples": failed[:10],
           "kind": "interval arithmetic (outward rounding, python decimal): rigorous for the certified paths"}
    text = json.dumps(out, indent=1)
    print(text)
    if args.out:
        args.out.write_text(text + "\n")


if __name__ == "__main__":
    main()
