"""Recheck recorded paths with an independent implementation (Python decimal, 3D hinge rotations).

Usage:
  PYTHONPATH=python python3 -m durer.verify_paths output/template/K0_P1024_L12/paths.jsonl [--digits 500]

For each path f0, ..., fk the faces are unfolded into the plane of f0 by rotating each face about
the shared edge until its normal agrees with the previous face's normal (Rodrigues' formula,
composed as 3D rigid motions), instead of the planar frames and complex maps of mope_search.
The end faces f0 and fk are then tested for overlapping interiors by separating lines with a
tolerance of 10^-(digits - 60) times the lengths involved. Reports how many records agree
("overlap"), disagree, or are too close to call, and compares the overlap depth with the value
written by mope_search. Numerical (decimal floating point, round half even), not interval
arithmetic.
"""

import argparse
import json
import math
from decimal import Decimal, getcontext
from pathlib import Path

from .template import load


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def unit(a):
    return scale(a, 1 / dot(a, a).sqrt())


def matmul(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def matvec(A, x):
    return tuple(A[i][0] * x[0] + A[i][1] * x[1] + A[i][2] * x[2] for i in range(3))


def rotation(axis, c, s):
    """Rotation by the angle with cosine c and sine s about the unit vector axis."""
    x, y, z = axis
    t = 1 - c
    return ((c + x * x * t, x * y * t - z * s, x * z * t + y * s),
            (y * x * t + z * s, c + y * y * t, y * z * t - x * s),
            (z * x * t - y * s, z * y * t + x * s, c + z * z * t))


class Unfolder:
    def __init__(self, squeeze_log2, digits, template=None):
        getcontext().prec = digits
        self.t = template if template is not None else load("lean")
        two = Decimal(2)
        self.P = []
        for X, Y, H in self.t.rows:
            self.P.append((Decimal(X) / two ** 168, Decimal(Y) / two ** 168,
                           -Decimal(H) / two ** (312 + squeeze_log2)))
        self.normal = []
        for a, b, c in self.t.faces:
            self.normal.append(unit(cross(sub(self.P[b], self.P[a]), sub(self.P[c], self.P[a]))))

    def unfold_end_faces(self, face_ids):
        """2D coordinates (in a frame of f0's plane) of the vertices of f0 and fk."""
        P, F = self.P, self.t.faces
        A = ((Decimal(1), Decimal(0), Decimal(0)), (Decimal(0), Decimal(1), Decimal(0)),
             (Decimal(0), Decimal(0), Decimal(1)))
        tr = (Decimal(0), Decimal(0), Decimal(0))   # x -> A x + tr maps the current face into f0's plane
        for prev, cur in zip(face_ids, face_ids[1:]):
            shared = [v for v in F[prev] if v in F[cur]]
            if len(shared) != 2:
                raise ValueError(f"faces {prev}, {cur} do not share an edge")
            u, v = shared
            axis = unit(sub(P[v], P[u]))
            n_cur, n_prev = self.normal[cur], self.normal[prev]
            c = dot(n_cur, n_prev)
            s = dot(cross(n_cur, n_prev), axis)
            Rm = rotation(axis, c, s)
            # x -> Rm (x - u) + u, then the current map
            Ru = matvec(Rm, P[u])
            shift = (P[u][0] - Ru[0], P[u][1] - Ru[1], P[u][2] - Ru[2])
            tr = tuple(a + b for a, b in zip(matvec(A, shift), tr))
            A = matmul(A, Rm)
        f0, fk = face_ids[0], face_ids[-1]
        a0, b0, _ = F[f0]
        e1 = unit(sub(P[b0], P[a0]))
        e2 = cross(self.normal[f0], e1)
        origin = P[a0]

        def to2d(x):
            d = sub(x, origin)
            return (dot(d, e1), dot(d, e2))

        tri0 = [to2d(P[w]) for w in F[f0]]
        trik = [to2d(tuple(a + b for a, b in zip(matvec(A, P[w]), tr))) for w in F[fk]]
        return tri0, trik


def overlap(T, S, tol_exp):
    """'yes' / 'no' / 'unsure' for open triangles T, S (both counterclockwise) and the depth."""
    tol_unit = Decimal(10) ** (-tol_exp)
    all_cut = True
    depth = None
    for X, Y in ((T, S), (S, T)):
        for k in range(3):
            p, q = X[k], X[(k + 1) % 3]
            ux, uy = q[0] - p[0], q[1] - p[1]
            lu = abs(ux) + abs(uy)
            all_neg, best = True, None
            for b in Y:
                wx, wy = b[0] - p[0], b[1] - p[1]
                val = ux * wy - uy * wx
                tol = tol_unit * (lu + abs(wx) + abs(wy))
                if not (val < -tol):
                    all_neg = False
                if val > tol:
                    d = val / lu
                    best = d if best is None else max(best, d)
            if all_neg:
                return "no", None
            if best is None:
                all_cut = False
            else:
                depth = best if depth is None else min(depth, best)
    return ("yes", depth) if all_cut else ("unsure", None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", type=Path)
    ap.add_argument("--digits", type=int, default=500)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--template-json", type=Path, default=None, help="a variant template (template.json)")
    args = ap.parse_args(argv)

    records = [json.loads(l) for l in args.paths.read_text().splitlines() if l.strip()]
    if not records:
        print("no records")
        return
    K = -records[0]["numeric"]["squeeze_log2"]
    tmpl = None
    if args.template_json:
        from .template import load_json
        tmpl = load_json(args.template_json)
    unf = Unfolder(K, args.digits, tmpl)
    counts = {"yes": 0, "no": 0, "unsure": 0}
    worst_depth_diff = 0.0
    for rec in records:
        ids = [f["face_id"] for f in rec["faces"]]
        tri0, trik = unf.unfold_end_faces(ids)
        verdict, depth = overlap(tri0, trik, args.digits - 60)
        counts[verdict] += 1
        if verdict == "yes" and "depth_log2" in rec["overlap"]:
            # log2 of a Decimal that may be far below the range of a double
            d = float(depth.ln() / Decimal(2).ln()) if depth > 0 else float("-inf")
            worst_depth_diff = max(worst_depth_diff, abs(d - rec["overlap"]["depth_log2"]))
    summary = {
        "paths_file": str(args.paths),
        "records": len(records),
        "digits": args.digits,
        "squeeze_log2": -K,
        "overlap_confirmed": counts["yes"],
        "no_overlap": counts["no"],
        "unsure": counts["unsure"],
        "largest_difference_of_depth_log2": worst_depth_diff,
        "kind": "numerical (Python decimal), independent of mope_search",
    }
    print(json.dumps(summary, indent=1))
    if args.out:
        args.out.write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
