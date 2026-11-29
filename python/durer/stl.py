"""STL files of the solid made of four copies of a cap (durer.solid_of).

Usage (from the root of the repository):
  PYTHONPATH=python python3 -m durer.stl --template-json output/small/unit/cap/template.json \
        --out output/small/unit/stl [--squeeze-log2 0]

Writes two ASCII STL files and a summary:

  solid.stl            The solid of the table, before any squeeze: the tetrahedron A = (0,0,0),
                       B = (1,0,0), D = (0,1,0), C = (1,1,1) with a cap on each face (X, Y in units
                       of 2^-168, Z in units of 2^-312). The proof draft is about its vertical
                       squeezes z -> s z with 0 < s <= 2^-128 (--squeeze-log2 K writes s = 2^-K;
                       a viewer then shows a flat square). The exact coordinates are rounded to
                       doubles, so this file is NOT the solid: vertices closer than about 1e-16
                       fall together (most viewers use single precision and lose more), and the
                       caps are at most 2^-16 high. A viewer shows a tetrahedron whose faces are
                       cut into triangles. The facet normals are computed from the exact
                       coordinates.
  solid_schematic.stl  A drawing for the eye, NOT the solid and not a counterexample: the same
                       stacked triangulation (same faces, same vertex numbers), but every interior
                       vertex of the cap is put at the centroid of the triangle it is stacked into,
                       with a height chosen to be visible, and the caps are put on the same
                       tetrahedron. It is strictly convex (checked here in exact rationals).
  summary.json         counts, and how much of the solid survives the rounding to doubles / floats
  solid.png, solid_schematic.png
                       pictures of the two files (seen from above and from below, parallel
                       projection, edges drawn), made here without any library

Vertex k of both files is row k of the solid (durer.solid_of.cell_index).
"""

import argparse
import json
import struct
import zlib
from fractions import Fraction as Fr
from pathlib import Path

from . import gadget, recipe, solid_of
from .cells import M_LIFT, N_PLANE
from .template import load_json


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def solid_faces(t):
    faces = []
    for k in range(4):
        for a, b, c in t.faces:
            A, B, C = (solid_of.cell_index(k, v, t.n) for v in (a, b, c))
            faces.append((A, C, B) if k in (0, 2) else (A, B, C))
    return faces


def outward(P, faces):
    """Faces turned counterclockwise as seen from outside; raises if the solid is not strictly convex."""
    centre = tuple(sum(p[i] for p in P) / len(P) for i in range(3))
    out = []
    for a, b, c in faces:
        n = _cross(_sub(P[b], P[a]), _sub(P[c], P[a]))
        out.append((a, b, c) if _dot(n, _sub(centre, P[a])) < 0 else (a, c, b))
    edge = {}
    for f, (a, b, c) in enumerate(out):
        for u, v in ((a, b), (b, c), (c, a)):
            edge[(u, v)] = f
    for (u, v), f in edge.items():
        g = edge.get((v, u))
        if g is None:
            raise ValueError("the surface is not closed or not consistently oriented")
        a, b, c = out[f]
        d = [w for w in out[g] if w not in (u, v)][0]
        n = _cross(_sub(P[b], P[a]), _sub(P[c], P[a]))
        if _dot(n, _sub(P[d], P[a])) >= 0:
            raise ValueError(f"not strictly convex at the edge {(u, v)}")
    return out


def unit_normal(P, f):
    a, b, c = f
    n = _cross(_sub(P[b], P[a]), _sub(P[c], P[a]))
    m = max(abs(x) for x in n)
    v = [float(x / m) for x in n]
    r = sum(x * x for x in v) ** 0.5
    return [x / r for x in v]


def write_stl(path, name, P, faces):
    lines = [f"solid {name}"]
    for f in faces:
        n = unit_normal(P, f)
        lines.append("facet normal %r %r %r" % tuple(n))
        lines.append(" outer loop")
        for v in f:
            lines.append("  vertex %r %r %r" % tuple(float(x) for x in P[v]))
        lines.append(" endloop")
        lines.append("endfacet")
    lines.append(f"endsolid {name}")
    Path(path).write_text("\n".join(lines) + "\n")


def survives(P, faces, single):
    """How many vertices stay distinct and how many facets keep three distinct corners after rounding."""
    def rnd(x):
        return struct.unpack("f", struct.pack("f", float(x)))[0] if single else float(x)
    Q = [tuple(rnd(x) for x in p) for p in P]
    return {"distinct_vertices": len(set(Q)),
            "facets_with_three_distinct_corners": sum(len({Q[v] for v in f}) == 3 for f in faces)}


def _view(P, faces, normals, eye, up, size, img, x0):
    """Draw the faces turned toward `eye` into img (size x size pixels, starting at column x0)."""
    def unit(v):
        r = sum(x * x for x in v) ** 0.5
        return tuple(x / r for x in v)
    d = unit(eye)
    right = unit(_cross(up, d))
    top = _cross(d, right)
    light = unit(tuple(d[i] + 0.5 * right[i] + 0.7 * top[i] for i in range(3)))
    Q = [(_dot(p, right), _dot(p, top)) for p in P]
    lo = [min(q[i] for q in Q) for i in (0, 1)]
    hi = [max(q[i] for q in Q) for i in (0, 1)]
    scale = (size - 40) / max(hi[0] - lo[0], hi[1] - lo[1])
    S = [(x0 + size / 2 + (q[0] - (lo[0] + hi[0]) / 2) * scale, size / 2 - (q[1] - (lo[1] + hi[1]) / 2) * scale) for q in Q]
    width = len(img) // (3 * size)

    def put(x, y, c):
        if x0 <= x < x0 + size and 0 <= y < size:
            o = 3 * (y * width + x)
            img[o:o + 3] = c

    seen = []
    for f, n in zip(faces, normals):
        if _dot(n, d) <= 1e-12:
            continue
        seen.append(f)
        g = int(255 * (0.45 + 0.55 * max(0.0, _dot(n, light))))
        col = bytes((g, g, min(255, g + 12)))
        (ax, ay), (bx, by), (cx, cy) = (S[v] for v in f)
        det = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if det == 0:
            continue
        for y in range(int(min(ay, by, cy)), int(max(ay, by, cy)) + 2):
            for x in range(int(min(ax, bx, cx)), int(max(ax, bx, cx)) + 2):
                w1 = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / det
                w2 = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / det
                if w1 >= -1e-9 and w2 >= -1e-9 and w1 + w2 <= 1 + 1e-9:
                    put(x, y, col)
    for f in seen:
        for i in range(3):
            (ax, ay), (bx, by) = S[f[i]], S[f[(i + 1) % 3]]
            steps = int(max(abs(bx - ax), abs(by - ay))) + 1
            for k in range(steps + 1):
                put(int(round(ax + (bx - ax) * k / steps)), int(round(ay + (by - ay) * k / steps)), b"\x28\x28\x30")


def write_png(path, P, faces, size=900):
    """Two parallel projections side by side: from above (the cells on ABC and ADC) and from below.
    Which faces are turned toward the eye is decided with the exact normals."""
    F = [tuple(float(x) for x in p) for p in P]
    normals = [unit_normal(P, f) for f in faces]
    width = 2 * size
    img = bytearray(b"\xff" * (3 * width * size))
    _view(F, faces, normals, (-0.55, -0.75, 1.0), (0.0, 0.0, 1.0), size, img, 0)
    _view(F, faces, normals, (0.75, 0.55, -1.0), (0.0, 0.0, 1.0), size, img, size)
    raw = b"".join(b"\x00" + bytes(img[3 * width * y:3 * width * (y + 1)]) for y in range(size))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, size, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def exact_solid(t, squeeze_log2=0):
    rows, _ = solid_of.build(t)
    return [(Fr(X, N_PLANE), Fr(Y, N_PLANE), Fr(Z, N_PLANE * M_LIFT << squeeze_log2)) for X, Y, Z in rows]


def schematic_cap(t, kappa=0.3, decay=0.6):
    """The same stacked triangulation with every interior vertex at the centroid of its triangle.
    The prominence of a vertex is kappa * decay^depth times the distance from the centroid to the
    nearest side of its triangle (so that no face is steep), and at most half of the largest
    prominence that keeps the cap convex."""
    B = gadget.Builder()
    depth = [0, 0, 0]
    for k, birth in enumerate(t.birth, start=3):
        pts = [B.P[v] for v in birth]
        p = tuple(sum(q[i] for q in pts) / 3 for i in (0, 1))
        d = max(depth[v] for v in birth)
        area2 = abs(float(B.orient(*pts)))
        side = max(((float(pts[i][0] - pts[j][0])) ** 2 + (float(pts[i][1] - pts[j][1])) ** 2) ** 0.5
                   for i, j in ((0, 1), (1, 2), (2, 0)))
        tt = Fr(kappa * decay ** d * area2 / side / 3).limit_denominator(1 << 24)
        tm = B.tmax(birth, p)
        if tm is not None:
            tt = min(tt, tm / 2)
        B.add(t.names[k] if t.names else str(k), p, t=tt, face=birth)
        depth.append(d + 1)
    if sorted(tuple(sorted(f)) for f in B.faces) != sorted(tuple(sorted(f)) for f in t.faces):
        raise ValueError("the drawing does not have the faces of the cap")
    fo_cap = recipe.to_cap(B.rows)      # raises if it is not a strictly convex stacked cap
    assert fo_cap.n == t.n
    return B


def schematic_solid(t, B, lam):
    n = t.n
    P = [None] * (4 * (n - 3) + 4)
    for k in range(4):
        for v in range(n):
            (x, y), h = B.P[v], lam * B.H[v]
            P[solid_of.cell_index(k, v, n)] = {0: (x, y, -h), 1: (1 - y, 1 - x, 1 - x - y - h),
                                               2: (1 - x, y, y + h), 3: (y, 1 - x, y + h)}[k]
    return P


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--squeeze-log2", type=int, default=0, help="write the squeeze s = 2^-K of the solid (default 0)")
    args = ap.parse_args(argv)
    t = load_json(args.template_json)
    if t.birth is None:
        raise SystemExit("the cap is not given as a stacked triangulation")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    faces = solid_faces(t)
    summary = {"cap": args.template_json, "vertices": 4 * (t.n - 3) + 4, "facets": len(faces)}

    P = exact_solid(t, args.squeeze_log2)
    F = outward(P, faces)
    write_stl(out / "solid.stl", "solid", P, F)
    write_png(out / "solid.png", P, F)
    summary["solid.stl"] = {
        "note": "exact coordinates rounded to doubles; not the solid itself",
        "squeeze_log2": -args.squeeze_log2,
        "strictly_convex_in_exact_coordinates": True,
        "largest_height_of_a_cap_log2": round(max(recipe._lg(Fr(r[2], N_PLANE * M_LIFT)) for r in t.rows[3:])
                                              - args.squeeze_log2, 1),
        "as_doubles": survives(P, F, single=False),
        "as_single_precision": survives(P, F, single=True),
    }

    B = schematic_cap(t)
    lam = Fr(1)
    while True:
        Q = schematic_solid(t, B, lam)
        try:
            G = outward(Q, faces)
            break
        except ValueError:
            lam /= 2
    write_stl(out / "solid_schematic.stl", "solid_schematic", Q, G)
    write_png(out / "solid_schematic.png", Q, G)
    summary["solid_schematic.stl"] = {
        "note": "a drawing with the same stacked triangulation; not the solid, not a counterexample",
        "strictly_convex_in_exact_coordinates": True,
        "height_factor": str(lam),
        "as_single_precision": survives(Q, G, single=True),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
