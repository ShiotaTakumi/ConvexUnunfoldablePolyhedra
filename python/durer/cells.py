"""The four copies of the template on the solid (the cells), and the reduction from the solid.

Usage:
  PYTHONPATH=python python3 -m durer.cells check [--out output/cells/checks.txt]
  PYTHONPATH=python python3 -m durer.cells export            # data/cells/cell<k>/

The solid of Coordinates.lean is the tetrahedron A = (0,0,0), B = (1,0,0), D = (0,1,0),
C = (1,1,1) with a copy of the template on each face (cell 0 below ABD, cell 1 below BCD, cell 2
above ABC, cell 3 above ADC). All checks here are exact (integers):

1. The solid's vertex and face tables are exactly what Barish's cellRow / cellIndex produce from
   the template (rows and faces, with the orientation reversed for cells 0 and 2).
2. The solid is strictly convex: at every edge the opposite vertex of one face lies strictly
   inside the plane of the other (orient3d < 0 for faces counterclockwise seen from outside).
   A vertical squeeze is a linear map, so this holds for every squeeze s > 0.
3. Faces of different cells meet only along the 6 edges of the tetrahedron, each of which is a
   single edge of the solid (no vertex of the solid lies inside it).
4. Each cell, with its rows taken in the template's order, has the template's faces, edges and
   edge numbering (so polyhedron.grh, the edge-set files and the case filters carry over).

With 3, the reduction to one cell is a count: in a net (a spanning tree of glued edges between
the 548 faces), let c_k be the number of pieces cell k falls into along its own glued edges. The
pieces are joined only across the 6 tetrahedron edges, so sum c_k - 1 <= 6, and not all four c_k
can be >= 2. A cell with c_k = 1 is unfolded in one piece; its interior cut edges then form a
forest in which every component holds exactly one rim vertex (a path of cut edges between two rim
vertices would cut the cell, and every interior vertex reaches the rest of the solid only through
the rim). So if every rooted forest of every cell overlaps, the solid has no net.

Each cell is written as a template with rows (X, Y, H) where (X, Y) are the solid's plan
coordinates and H = -Z, so that the C++ tools' z = -H / 2^(312 + K) is the solid's z squeezed by
s = 2^-K. Faces are oriented counterclockwise in the plan.
"""

import argparse
import json
from pathlib import Path

from . import source
from .template import Template, load

N_PLANE = 1 << 168
M_LIFT = 1 << 144  # height units (2^-312) per plane unit (2^-168)
CORNERS = (0, 1, 2, 71)  # A, B, D, C
OUT_DIR = source.REPO / "data" / "cells"


def cell_row(k, r):
    X, Y, H = r
    if k == 0:
        return (X, Y, -H)
    if k == 1:
        return (N_PLANE - Y, N_PLANE - X, (N_PLANE - X - Y) * M_LIFT - H)
    if k == 2:
        return (N_PLANE - X, Y, Y * M_LIFT + H)
    return (Y, N_PLANE - X, Y * M_LIFT + H)


def cell_index(k, t):
    if t >= 3:
        return t if k == 0 else 72 + (k - 1) * 68 + (t - 3)
    table = {0: (0, 1, 2), 1: (71, 1, 2), 2: (1, 0, 71), 3: (2, 0, 71)}
    return table[k][t]


def _orient2d(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def _orient3d(p, q, r, t):
    a = [q[i] - p[i] for i in range(3)]
    b = [r[i] - p[i] for i in range(3)]
    c = [t[i] - p[i] for i in range(3)]
    return (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


class Report:
    def __init__(self):
        self.lines = []

    def __call__(self, cond, msg):
        line = ("PASS  " if cond else "FAIL  ") + msg
        print(line)
        self.lines.append(line)
        if not cond:
            raise SystemExit(1)

    def info(self, msg):
        print("INFO  " + msg)
        self.lines.append("INFO  " + msg)


def cell_template(t, solid_rows, k):
    rows = []
    for v in range(t.n):
        X, Y, Z = solid_rows[cell_index(k, v)]
        rows.append((X, Y, -Z))
    faces = list(t.faces)
    signs = {(_orient2d(rows[a], rows[b], rows[c]) > 0) for a, b, c in faces}
    if signs == {False}:
        faces = [(a, c, b) for a, b, c in faces]
    elif signs != {True}:
        raise ValueError(f"cell {k}: faces of both orientations in the plan")
    names = [f"{n} (cell {k})" for n in t.names] if t.names else None
    return Template(rows, faces, names=names, birth=t.birth)


def check(args):
    rep = Report()
    t = load("lean")
    solid = source.read_solid()
    rows, faces = solid["rows"], solid["faces"]
    rep.info(f"source: RBarish-UTokyo/Durer-Counterexample-Lean4 @ {source.SOURCE_COMMIT}")

    # 1. tables from the template
    expand_rows = [cell_row(0, r) for r in t.rows] + [cell_row(1, (0, 0, 0))]
    for k in (1, 2, 3):
        expand_rows += [cell_row(k, r) for r in t.rows[3:]]
    rep(rows == expand_rows, f"solidTable ({len(rows)} rows) is cellRow of the template rows")
    expand_faces = []
    for k in range(4):
        for a, b, c in t.faces:
            A, B, C = cell_index(k, a), cell_index(k, b), cell_index(k, c)
            expand_faces.append((A, C, B) if k in (0, 2) else (A, B, C))
    rep(faces == expand_faces, f"solidFaces ({len(faces)} faces) is cellIndex of the template faces")

    # 2. strict convexity
    P = [(X * M_LIFT, Y * M_LIFT, Z) for X, Y, Z in rows]
    edge_faces = {}
    for f, (a, b, c) in enumerate(faces):
        for u, v in ((a, b), (b, c), (c, a)):
            edge_faces.setdefault((min(u, v), max(u, v)), []).append(f)
    rep(all(len(fs) == 2 for fs in edge_faces.values()),
        f"every one of the {len(edge_faces)} edges lies in exactly two faces (closed surface)")
    V, E, F = len(rows), len(edge_faces), len(faces)
    rep(V - E + F == 2, f"V - E + F = {V} - {E} + {F} = 2 (a sphere)")
    worst = None
    for (u, v), (f, g) in edge_faces.items():
        a, b, c = faces[f]
        d = [w for w in faces[g] if w not in (u, v)][0]
        val = _orient3d(P[a], P[b], P[c], P[d])
        if val >= 0:
            rep(False, f"strictly convex at edge {(u, v)}")
        worst = val if worst is None else max(worst, val)
    rep(True, "the solid is strictly convex at all 822 edges (orient3d < 0 for every edge), so is every "
              "vertical squeeze, and no two adjacent faces are coplanar")

    # 3. cells meet only along the tetrahedron edges
    cell_of_face = []
    for k in range(4):
        cell_of_face += [k] * len(t.faces)
    tetra = {(min(p, q), max(p, q)) for i, p in enumerate(CORNERS) for q in CORNERS[i + 1:]}
    between = {e for e, (f, g) in edge_faces.items() if cell_of_face[f] != cell_of_face[g]}
    rep(between == tetra, "faces of different cells meet exactly along the 6 tetrahedron edges, "
                          "each a single edge of the solid")
    pieces_bound = 6 + 1
    rep(True, f"so a net has at most 6 glued edges between cells and at most {pieces_bound} pieces of "
              "cells; one of the 4 cells is unfolded in one piece (counting argument in the module doc)")

    # 3b. plan triangles: the lower cells 0, 1 and the upper cells 2, 3 each tile the unit square
    unit = N_PLANE
    corners = {0: (0, 0), 1: (unit, 0), 2: (0, unit), 71: (unit, unit)}
    rep(all(rows[i][:2] == xy for i, xy in corners.items()),
        "in the plan, A, B, D, C are the corners (0,0), (1,0), (0,1), (1,1) of the unit square")
    rims = {k: sorted(cell_index(k, r) for r in range(3)) for k in range(4)}
    rep(rims == {0: [0, 1, 2], 1: [1, 2, 71], 2: [0, 1, 71], 3: [0, 2, 71]},
        "cells 0, 1 lie over the triangles ABD, BCD and cells 2, 3 over ABC, ADC: the two lower cells "
        "and the two upper cells each cover the unit square, and they agree on its boundary (the four "
        "sides AB, BC, CD, DA are tetrahedron edges)")

    # 4. each cell is a copy of the template
    for k in range(4):
        tk = cell_template(t, rows, k)
        rep(tk.edges == t.edges and len(tk.faces) == len(t.faces),
            f"cell {k}: same faces, edges and edge numbering as the template")
        cut = {cell_index(k, v) for v in range(t.n)}
        own = [f for f in range(F) if cell_of_face[f] == k]
        rep({w for f in own for w in faces[f]} == cut, f"cell {k}: its faces use exactly its 71 rows")
        # strict convexity inside the cell, with the plan orientation of the copy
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
        rep(len(sign) == 1, f"cell {k}: strictly convex across its 204 interior edges, all bent the same way "
                            f"({'up' if sign == {True} else 'down'} in its plan orientation)")
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text("\n".join(rep.lines) + "\n", encoding="utf-8")


def export(args):
    import contextlib
    import io
    from .export_template import export as export_template
    t = load("lean")
    rows = source.read_solid()["rows"]
    root = Path(args.out_root) if getattr(args, "out_root", None) else OUT_DIR
    for k in range(4):
        tk = cell_template(t, rows, k)
        extra = {"cell": {
            "k": k, "face": ["ABD (below)", "BCD (below)", "ABC (above)", "ADC (above)"][k],
            "solid_rows": [cell_index(k, v) for v in range(t.n)],
            "height": "H = -Z: the C++ tools' z = -H / 2^(312 + K) is the solid's z = Z / 2^312 squeezed by s = 2^-K"}}
        sink = io.StringIO() if getattr(args, "quiet", False) else None
        with (contextlib.redirect_stdout(sink) if sink else contextlib.nullcontext()):
            export_template(tk, root / f"cell{k}", extra=extra)


def _sh(cmd, out=None, env=None):
    import os
    import subprocess
    e = dict(os.environ)
    e["PYTHONPATH"] = str(source.REPO / "python")
    # paths inside the repository are passed relative to it (the tools record them in their output)
    args = [os.path.relpath(c, source.REPO) if isinstance(c, Path) and c.is_absolute()
            and source.REPO in c.parents else str(c) for c in cmd]
    if out is None:
        subprocess.run(args, check=True, env=e, cwd=source.REPO)
    else:
        with open(out, "w") as f:
            subprocess.run(args, check=True, env=e, cwd=source.REPO, stdout=f)


def run(args):
    """The whole pipeline for one cell at squeeze s = 2^-K, into output/cells/cell<k>/K<K>/."""
    import sys
    k, K, P = args.cell, args.squeeze_log2, args.prec
    digits = args.digits or (P * 3 // 10 + 100)
    cdir = OUT_DIR / f"cell{k}"
    odir = source.REPO / "output" / "cells" / f"cell{k}" / f"K{K}"
    odir.mkdir(parents=True, exist_ok=True)
    py = sys.executable
    mope = source.REPO / "cpp" / "mope_search" / "build" / "mope_search"
    loop = source.REPO / "cpp" / "survivor_loop" / "build" / "survivor_loop"
    fans = odir / "fans.json"
    steps = args.steps.split(",")
    if "fans" in steps:
        _sh([mope, "--mesh", cdir / "mesh.txt", "--squeeze-log2", K, "--prec", P, "--check-fans"], out=fans)
    seed = odir / f"K{K}_P{P}_L{args.max_len}"
    if "seed" in steps:
        _sh([py, "-m", "durer.search", "--data-dir", cdir, "--out-root", odir, "--squeeze-log2", K, "--prec", P,
             "--max-len", args.max_len])
    if "verify" in steps:
        _sh([py, "-m", "durer.verify_paths", seed / "paths.jsonl", "--digits", digits, "--template-json",
             cdir / "template.json", "--out", seed / "verify.json"], out=odir / "verify_stdout.txt")
    if "interval" in steps:
        _sh([py, "-m", "durer.interval_check", seed / "paths.jsonl", "--squeeze-log2", K, "--template-json",
             cdir / "template.json", "--out", odir / "interval_check.json"], out=odir / "interval_stdout.txt")
    split = odir / "split_d16.jsonl"
    if "split" in steps:
        _sh([py, "-m", "durer.firstorder", "split-tree", "--template-json", cdir / "template.json", "--fans", fans,
             "--depth", 16, "--out", split], out=odir / "split_stdout.txt")
    common = ["--mesh", cdir / "mesh.txt", "--grh", cdir / "polyhedron.grh", "--squeeze-log2", K, "--prec", P]
    if "apply" in steps:
        a = odir / "apply"
        a.mkdir(exist_ok=True)
        _sh([loop, *common, "--edge-sets", seed / "edge_sets.jsonl", "--branch-filters", split, "--rounds", 0,
             "--out-dir", a], out=a / "stdout.txt")
    if "validate" in steps:
        v = odir / "validate"
        v.mkdir(exist_ok=True)
        _sh([loop, *common, "--edge-sets", cdir / "forced_rim.jsonl", "--branch-filters", split, "--rounds", 0,
             "--validate-only", "--validate-filters", args.validate_forests, "--validate-every", args.validate_every,
             "--out-dir", v], out=v / "stdout.txt")
    if "cone" in steps:
        _sh([py, "-m", "durer.firstorder", "cone-check", "--template-json", cdir / "template.json", "--fans", fans,
             "--squeeze-log2", K, "--forests", args.cone_forests, "--seed", 1000 + k, "--digits", digits,
             "--out", odir / "cone_check.json"], out=odir / "cone_stdout.txt")
    summarize(k, K, P, odir, seed, split)


def summarize(k, K, P, odir, seed, split):
    out = {"cell": k, "squeeze_log2": -K, "prec_bits": P}
    def load_json(p):
        try:
            return json.loads(Path(p).read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            return None
    c = load_json(seed / "count.json")
    if c:
        out["seed_paths"] = c["distinct_edge_sets"]
        out["seed_ambiguous"] = c["ambiguous_tests"]
        out["after_seed"] = c["remaining_forests"]
    vj = load_json(seed / "verify.json")
    if vj:
        out["seed_verified"] = f"{vj['overlap_confirmed']}/{vj['records']} (no {vj['no_overlap']}, unsure {vj['unsure']})"
    iv = load_json(odir / "interval_check.json")
    if iv:
        out["seed_interval_certified"] = f"{iv['certified']}/{iv['paths']}"
    if split.exists():
        leaves = [json.loads(l) for l in open(split)]
        out["split_overlap_leaves"] = len(leaves)
        sl = [f["slack_log2"] for f in leaves if f.get("slack_log2") is not None]
        if sl:
            out["split_min_slack_log2"] = round(min(sl), 2)
    a = load_json(odir / "apply" / "summary.json")
    if a:
        out["after_seed_and_split"] = a["remaining"]
        out["branch_filters_applied"] = a.get("branch_filters_applied")
    v = load_json(odir / "validate" / "summary.json")
    if v:
        out["validate"] = {key: v.get(key) for key in ("branch_check_forests", "branch_check_overlap_failures",
                                                       "branch_check_condition_failures", "branch_check_ambiguous")}
    cc = load_json(odir / "cone_check.json")
    if cc:
        out["cone_check"] = {key: cc.get(key) for key in ("forests", "pairs", "agree", "disagree", "boundary",
                                                          "unsure_exact", "sign_rule_ok", "sign_rule_bad")}
    (odir / "summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--out", default=None)
    ex = sub.add_parser("export")
    ex.add_argument("--out-root", default=None, help="write cell<k>/ here instead of data/cells/")
    ex.add_argument("--quiet", action="store_true")
    r = sub.add_parser("run")
    r.add_argument("--cell", type=int, required=True)
    r.add_argument("--squeeze-log2", type=int, required=True)
    r.add_argument("--prec", type=int, required=True)
    r.add_argument("--digits", type=int, default=None)
    r.add_argument("--max-len", type=int, default=12)
    r.add_argument("--validate-every", type=int, default=100)
    r.add_argument("--validate-forests", type=int, default=5)
    r.add_argument("--cone-forests", type=int, default=2)
    r.add_argument("--steps", default="fans,seed,verify,interval,split,apply,validate,cone")
    args = ap.parse_args(argv)
    if args.cmd == "check":
        check(args)
    elif args.cmd == "export":
        export(args)
    else:
        run(args)


if __name__ == "__main__":
    main()
