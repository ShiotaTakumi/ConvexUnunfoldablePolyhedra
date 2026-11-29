"""Exact checks of the template data (integer and rational arithmetic only).

Usage:  PYTHONPATH=python python3 -m durer.check_template [--out output/template/checks.txt]

Every check either passes or raises; the report lists what was checked.
"""

import argparse
import math
from fractions import Fraction
from pathlib import Path

from . import source
from .template import RIM, Template, canonical_cycle


def orient2d(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def orient3d(p, q, r, t):
    """det[q - p, r - p, t - p]; positive when t lies on the side of the normal (q-p) x (r-p)."""
    a = [q[i] - p[i] for i in range(3)]
    b = [r[i] - p[i] for i in range(3)]
    c = [t[i] - p[i] for i in range(3)]
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


class Report:
    def __init__(self):
        self.lines = []

    def ok(self, msg):
        self.lines.append("PASS  " + msg)
        print("PASS  " + msg)

    def info(self, msg):
        self.lines.append("INFO  " + msg)
        print("INFO  " + msg)

    def require(self, cond, msg):
        if not cond:
            print("FAIL  " + msg)
            raise SystemExit(1)
        self.ok(msg)


def check_sources(rep):
    lean = source.read_lean()
    if not source.README_FILE.exists():
        # The README of the original repository is not redistributed here. Where it is present,
        # its "Coordinates" tables are compared with Coordinates.lean (they agree at 02aa6aa).
        rep.info("README.md of the original repository is not included; its tables are not compared here")
        return Template(lean["rows"], lean["faces"], names=lean["names"], birth=lean["birth"])
    readme = source.read_readme()
    rep.require(lean["rows"] == readme["rows"],
                f"Coordinates.lean and README.md give the same {len(lean['rows'])} rows (X, Y, H)")
    rep.require(lean["birth"] == readme["birth"],
                f"Coordinates.lean and README.md give the same {len(lean['birth'])} birth triangles")
    rep.require(lean["faces"] == readme["faces"],
                f"Coordinates.lean and README.md give the same {len(lean['faces'])} faces")
    return Template(lean["rows"], lean["faces"], names=lean["names"], birth=lean["birth"])


def check_combinatorics(rep, t):
    V, F, E = t.n, len(t.faces), len(t.edges)
    rep.require((F, E) == (2 * V - 5, 3 * V - 6), f"V, F, E = {V}, {F}, {E} (a stacked triangulation has F = 2V - 5, E = 3V - 6)")
    rep.require(V - E + F == 1, "Euler characteristic of the disk: V - E + F = 1")
    rim = set(t.rim_edges)
    for eid, fs in enumerate(t.edge_faces):
        if eid in rim:
            if len(fs) != 1:
                rep.require(False, f"rim edge {t.edges[eid]} lies in exactly one face")
        elif len(fs) != 2:
            rep.require(False, f"interior edge {t.edges[eid]} lies in exactly two faces")
    rep.ok(f"the 3 rim edges lie in one face each, the other {E - 3} edges in two faces each")
    # Each interior edge is used once in each direction (consistent orientation).
    directed = set()
    for a, b, c in t.faces:
        for u, v in ((a, b), (b, c), (c, a)):
            if (u, v) in directed:
                rep.require(False, f"directed edge {(u, v)} used twice")
            directed.add((u, v))
    rep.ok("faces are consistently oriented (each directed edge used at most once)")
    rep.require(all(len(t.adjacency[v]) >= 3 for v in t.interior_vertices()),
                "every interior vertex has degree >= 3")


def check_birth(rep, t):
    """Rebuild the faces from the stacked insertions and compare with the face table."""
    rows = t.rows
    current = {canonical_cycle((0, 1, 2))}
    rep.require(orient2d(rows[0], rows[1], rows[2]) > 0, "rim triangle (0, 1, 2) is counterclockwise")
    for k, (a, b, c) in enumerate(t.birth):
        r = 3 + k
        key = canonical_cycle((a, b, c))
        if key not in current:
            rep.require(False, f"birth triangle of row {r} is a current face")
        if not (orient2d(rows[a], rows[b], rows[r]) > 0 and orient2d(rows[b], rows[c], rows[r]) > 0
                and orient2d(rows[c], rows[a], rows[r]) > 0):
            rep.require(False, f"row {r} lies strictly inside its birth triangle")
        current.remove(key)
        current |= {canonical_cycle((a, b, r)), canonical_cycle((b, c, r)), canonical_cycle((c, a, r))}
    rep.ok(f"each row 3..{t.n - 1} lies strictly inside its birth triangle, which is a face at that time")
    rep.require(current == {canonical_cycle(f) for f in t.faces},
                f"the stacked insertions give exactly the {len(t.faces)} faces of the table (same orientation)")


def check_plane(rep, t):
    rows = t.rows
    areas = [orient2d(rows[a], rows[b], rows[c]) for a, b, c in t.faces]
    rep.require(all(A > 0 for A in areas), "every face is counterclockwise in the plane")
    rep.require(sum(areas) == 1 << (2 * source.XY_BITS),
                "the faces' areas add up to the area of the rim triangle (they tile it)")
    pts = {(X, Y) for X, Y, _ in rows}
    rep.require(len(pts) == t.n, f"the {t.n} planar points are distinct")
    # Smallest distances (informative).
    d2min = min((rows[u][0] - rows[v][0]) ** 2 + (rows[u][1] - rows[v][1]) ** 2
                for u in range(t.n) for v in range(u))
    e2min = min((rows[u][0] - rows[v][0]) ** 2 + (rows[u][1] - rows[v][1]) ** 2 for u, v in t.edges)
    rep.info(f"smallest distance between two vertices in the plane: 2^{math.log2(d2min) / 2 - source.XY_BITS:.2f}")
    rep.info(f"shortest edge in the plane: 2^{math.log2(e2min) / 2 - source.XY_BITS:.2f}")
    amin = min(areas)
    rep.info(f"smallest face area in the plane: 2^{math.log2(amin) - 1 - 2 * source.XY_BITS:.2f}")


def check_heights(rep, t):
    rep.require(all(t.rows[v][2] == 0 for v in RIM), "the height is 0 at the 3 rim corners")
    rep.require(all(t.rows[v][2] > 0 for v in t.interior_vertices()), f"the height is > 0 at the {t.n - 3} interior vertices")
    hmax = max(t.rows[v][2] for v in range(t.n))
    rep.info(f"largest height h = {Fraction(hmax, 1 << source.H_BITS)} (row {[v for v in range(t.n) if t.rows[v][2] == hmax]})")


def check_convexity(rep, t):
    """The cap z = -s h / 2^16 must be strictly convex across every interior edge.

    For the interior edge u-v with faces (u, v, w) and (v, u, z), the point z must lie strictly
    above the plane of (u, v, w) (the solid is above the cap). orient3d is linear in the third
    coordinates, so its sign does not depend on the squeeze s > 0; we evaluate it at s = 1.
    """
    P = [t.cap_point_int(v) for v in range(t.n)]
    rim = set(t.rim_edges)
    worst = None
    for eid, (u0, v0) in enumerate(t.edges):
        if eid in rim:
            continue
        f, g = t.edge_faces[eid]
        # orient so that f contains the directed edge u -> v
        fa = t.faces[f]
        u, v = (u0, v0) if (u0, v0) in ((fa[0], fa[1]), (fa[1], fa[2]), (fa[2], fa[0])) else (v0, u0)
        w = [x for x in fa if x not in (u, v)][0]
        z = [x for x in t.faces[g] if x not in (u, v)][0]
        d = orient3d(P[u], P[v], P[w], P[z])
        if d <= 0:
            rep.require(False, f"cap is strictly convex across edge {(u, v)}")
        worst = d if worst is None else min(worst, d)
    rep.ok(f"the cap is strictly convex across all {len(t.edges) - 3} interior edges, for every squeeze s > 0 "
           "(no two adjacent faces coplanar)")


def check_slopes(rep, t):
    """Face normals within arctan(5 * 2^-16 * s) of the axis  <=>  |grad h| <= 5 on every face."""
    worst = Fraction(0)
    for a, b, c in t.faces:
        pts = [(Fraction(t.rows[v][0], 1 << source.XY_BITS), Fraction(t.rows[v][1], 1 << source.XY_BITS),
                Fraction(t.rows[v][2], 1 << source.H_BITS)) for v in (a, b, c)]
        (xa, ya, ha), (xb, yb, hb), (xc, yc, hc) = pts
        D = (xb - xa) * (yc - ya) - (yb - ya) * (xc - xa)
        gx = ((hb - ha) * (yc - ya) - (hc - ha) * (yb - ya)) / D
        gy = ((hc - ha) * (xb - xa) - (hb - ha) * (xc - xa)) / D
        worst = max(worst, gx * gx + gy * gy)
    rep.require(worst <= 25, "|grad h| <= 5 on every face (face normals within arctan(5 * 2^-16 * s) of the axis)")
    rep.info(f"largest |grad h| = {math.sqrt(worst):.6f}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--template-json", type=Path, default=None,
                    help="check a template written by export_template (e.g. a variant) instead of the original")
    args = ap.parse_args(argv)

    rep = Report()
    if args.template_json:
        from .template import load_json
        rep.info(f"template: {args.template_json}")
        t = load_json(args.template_json)
    else:
        rep.info(f"source: RBarish-UTokyo/Durer-Counterexample-Lean4 @ {source.SOURCE_COMMIT}")
        t = check_sources(rep)
    check_combinatorics(rep, t)
    check_birth(rep, t)
    check_plane(rep, t)
    check_heights(rep, t)
    check_convexity(rep, t)
    check_slopes(rep, t)
    rep.info("all checks use exact integer / rational arithmetic")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text("\n".join(rep.lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
