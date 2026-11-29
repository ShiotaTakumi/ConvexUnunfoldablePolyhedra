"""The solid made of four copies of a cap, for a cap other than the template of Coordinates.lean.

Usage:
  PYTHONPATH=python python3 -m durer.solid_of --template-json CAP/template.json --out-root DIR
        [--leaves FILE --seeds FILE --s0-log2 128]

The cap must have the faces and the edge numbering of the template (same stacked triangulation,
rows on the scales of data/template: X, Y in units of 2^-168, H in units of 2^-296). The solid is
built exactly as durer.cells describes for the original one: the tetrahedron A = (0,0,0),
B = (1,0,0), D = (0,1,0), C = (1,1,1) with the cap on each face (cellRow / cellIndex).

Checks, all exact (integers), the same as in durer.cells:
  * the surface is closed, V - E + F = 2, and strictly convex at every edge (so is every vertical
    squeeze);
  * faces of different cells meet exactly along the 6 edges of the tetrahedron;
  * each cell, with its rows in the cap's order, has the cap's faces, edges and edge numbering,
    and is strictly convex across its interior edges.
The four cells are written to DIR/cell<k>/ (template.json, mesh.txt, polyhedron.grh, ...). With
--leaves and --seeds, durer.certify is run on each cell.
"""

import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

from . import source
from .cells import M_LIFT, N_PLANE, Report, _orient2d, _orient3d, cell_row
from .export_template import export as export_template
from .template import Template, load, load_json


def cell_index(k, v, n):
    """Row of the solid for the row v of cell k, for a cap with n rows (durer.cells for n = 71)."""
    if v >= 3:
        return v if k == 0 else n + 1 + (k - 1) * (n - 3) + (v - 3)
    return {0: (0, 1, 2), 1: (n, 1, 2), 2: (1, 0, n), 3: (2, 0, n)}[k][v]


def cell_template(t, solid_rows, k):
    rows = []
    for v in range(t.n):
        X, Y, Z = solid_rows[cell_index(k, v, t.n)]
        rows.append((X, Y, -Z))
    faces = list(t.faces)
    signs = {(_orient2d(rows[a], rows[b], rows[c]) > 0) for a, b, c in faces}
    if signs == {False}:
        faces = [(a, c, b) for a, b, c in faces]
    elif signs != {True}:
        raise ValueError(f"cell {k}: faces of both orientations in the plan")
    names = [f"{x} (cell {k})" for x in t.names] if t.names else None
    return Template(rows, faces, names=names, birth=t.birth)


def build(t):
    n = t.n
    rows = [cell_row(0, r) for r in t.rows] + [cell_row(1, (0, 0, 0))]
    for k in (1, 2, 3):
        rows += [cell_row(k, r) for r in t.rows[3:]]
    faces = []
    for k in range(4):
        for a, b, c in t.faces:
            A, B, C = cell_index(k, a, n), cell_index(k, b, n), cell_index(k, c, n)
            faces.append((A, C, B) if k in (0, 2) else (A, B, C))
    return rows, faces


def check(t, rows, faces, rep):
    n = t.n
    rep(t.rows[0][:2] == (0, 0) and t.rows[1][:2] == (N_PLANE, 0) and t.rows[2][:2] == (0, N_PLANE)
        and all(r[2] == 0 for r in t.rows[:3]),
        f"the cap has {n} rows; its rim is the triangle (0,0), (1,0), (0,1) at height 0")
    t0 = load("lean")
    if n == t0.n:
        rep.info("the cap has the template's edges and edge numbering" if t.edges == t0.edges
                 else "the cap has as many rows as the template, but not its edges or edge numbering")
    P = [(X * M_LIFT, Y * M_LIFT, Z) for X, Y, Z in rows]
    edge_faces = {}
    for f, (a, b, c) in enumerate(faces):
        for u, v in ((a, b), (b, c), (c, a)):
            edge_faces.setdefault((min(u, v), max(u, v)), []).append(f)
    rep(all(len(fs) == 2 for fs in edge_faces.values()),
        f"every one of the {len(edge_faces)} edges lies in exactly two faces (closed surface)")
    V, E, F = len(rows), len(edge_faces), len(faces)
    rep(V - E + F == 2, f"V - E + F = {V} - {E} + {F} = 2 (a sphere)")
    for (u, v), (f, g) in edge_faces.items():
        a, b, c = faces[f]
        d = [w for w in faces[g] if w not in (u, v)][0]
        if _orient3d(P[a], P[b], P[c], P[d]) >= 0:
            rep(False, f"strictly convex at edge {(u, v)}")
    rep(True, f"the solid is strictly convex at all {E} edges (orient3d < 0), so is every vertical squeeze")
    cell_of_face = []
    for k in range(4):
        cell_of_face += [k] * len(t.faces)
    corner_rows = (0, 1, 2, n)
    tetra = {(min(p, q), max(p, q)) for i, p in enumerate(corner_rows) for q in corner_rows[i + 1:]}
    between = {e for e, (f, g) in edge_faces.items() if cell_of_face[f] != cell_of_face[g]}
    rep(between == tetra, "faces of different cells meet exactly along the 6 tetrahedron edges")
    unit = N_PLANE
    corners = {0: (0, 0), 1: (unit, 0), 2: (0, unit), n: (unit, unit)}
    rep(all(rows[i][:2] == xy for i, xy in corners.items()),
        "in the plan, A, B, D, C are the corners of the unit square")
    for k in range(4):
        tk = cell_template(t, rows, k)
        rep(tk.edges == t.edges and len(tk.faces) == len(t.faces),
            f"cell {k}: same faces, edges and edge numbering as the cap")
        Pk = [(X * M_LIFT, Y * M_LIFT, -H) for X, Y, H in tk.rows]
        sign = set()
        for e, (u0, v0) in enumerate(tk.edges):
            if e in tk.rim_edges:
                continue
            f, g = tk.edge_faces[e]
            fa = tk.faces[f]
            u, v = (u0, v0) if (u0, v0) in ((fa[0], fa[1]), (fa[1], fa[2]), (fa[2], fa[0])) else (v0, u0)
            w = [x for x in fa if x not in (u, v)][0]
            z = [x for x in tk.faces[g] if x not in (u, v)][0]
            sign.add(_orient3d(Pk[u], Pk[v], Pk[w], Pk[z]) > 0)
        rep(len(sign) == 1, f"cell {k}: strictly convex across its interior edges, all bent the same way")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template-json", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--leaves", default=None)
    ap.add_argument("--seeds", default=None)
    ap.add_argument("--s0-log2", type=int, default=128)
    args = ap.parse_args(argv)
    t = load_json(args.template_json)
    rows, faces = build(t)
    rep = Report()
    rep.info(f"cap: {args.template_json}; solid with {len(rows)} vertices and {len(faces)} faces")
    check(t, rows, faces, rep)
    root = Path(args.out_root)
    for k in range(4):
        tk = cell_template(t, rows, k)
        with contextlib.redirect_stdout(io.StringIO()):
            export_template(tk, root / f"cell{k}")
    summary = {"cap": args.template_json, "vertices": len(rows), "faces": len(faces), "checks": rep.lines}
    if args.leaves and args.seeds:
        env = dict(os.environ, PYTHONPATH=str(source.REPO / "python"))
        summary["certify"] = {}
        for k in range(4):
            p = subprocess.run([sys.executable, "-m", "durer.certify", "--template-json", str(root / f"cell{k}" / "template.json"),
                                "--leaves", args.leaves, "--seeds", args.seeds, "--s0-log2", str(args.s0_log2),
                                "--out", str(root / f"certificate_s{args.s0_log2}_cell{k}.json")],
                               cwd=source.REPO, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            lines = p.stdout.strip().splitlines()[-2:]
            print(f"cell {k}: " + " | ".join(lines))
            summary["certify"][f"cell{k}"] = {"exit": p.returncode, "lines": lines}
            if p.returncode != 0:
                (root / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
                raise SystemExit(1)
        summary["s0_log2"] = -args.s0_log2
    (root / "checks.txt").write_text("\n".join(rep.lines) + "\n", encoding="utf-8")
    (root / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
