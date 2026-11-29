"""Check one rooted forest of the cap independently: is it a rooted forest, and does it overlap?

Usage:
  PYTHONPATH=python python3 -m durer.verify_forest <file with "cut_edges"> --squeeze-log2 K [--digits 500]

1. Combinatorics (exact): the cut edges form a spanning tree of the template graph that contains
   the rim edges 0-1 and 0-2 (so, with the rim contracted, a rooted forest), and the uncut interior
   edges form a spanning tree of the 137 faces.
2. Geometry (numerical, Python decimal, independent of the C++ code): unfold all 137 faces into
   the plane of face 0 by 3D hinge rotations along the tree of uncut edges, and test every pair of
   faces that are not glued neighbors for overlapping interiors (separating lines, tolerance
   10^-(digits - 60) times the lengths). For the pairs that do not overlap, report the smallest
   separation margin: the largest, over the six edge lines, of the smallest distance by which the
   other triangle stays outside.
"""

import argparse
import json
import math
from decimal import Decimal
from pathlib import Path

from .template import load
from .verify_paths import Unfolder, cross, dot, matmul, matvec, rotation, sub, unit


def check_combinatorics(t, cut):
    n = t.n
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in cut:
        u, v = t.edges[e]
        ru, rv = find(u), find(v)
        if ru == rv:
            raise SystemExit(f"FAIL  cut edges contain a cycle (edge {e})")
        parent[ru] = rv
    if len(cut) != n - 1:
        raise SystemExit(f"FAIL  {len(cut)} cut edges, expected {n - 1}")
    e01, e12, e02 = t.rim_edges
    if e01 not in cut or e02 not in cut or e12 in cut:
        raise SystemExit("FAIL  the rim edges 0-1 and 0-2 must be cut and 1-2 not")
    glued = [e for e in range(len(t.edges)) if e not in cut and e not in t.rim_edges]
    if len(glued) != len(t.faces) - 1:
        raise SystemExit(f"FAIL  {len(glued)} glued interior edges, expected {len(t.faces) - 1}")
    return glued


def unfold_tree(unf, glued):
    """Rigid motions (A, tr) mapping each face into the plane of face 0, along the glued tree."""
    t = unf.t
    P, F = unf.P, t.faces
    nbr = {f: [] for f in range(len(F))}
    for e in glued:
        f, g = t.edge_faces[e]
        nbr[f].append(g)
        nbr[g].append(f)
    one, zero = Decimal(1), Decimal(0)
    motion = {0: (((one, zero, zero), (zero, one, zero), (zero, zero, one)), (zero, zero, zero))}
    parent = {0: None}
    queue = [0]
    for f in queue:
        A, tr = motion[f]
        for g in nbr[f]:
            if g in motion:
                continue
            u, v = [w for w in F[f] if w in F[g]]
            axis = unit(sub(P[v], P[u]))
            c = dot(unf.normal[g], unf.normal[f])
            s = dot(cross(unf.normal[g], unf.normal[f]), axis)
            Rm = rotation(axis, c, s)
            Ru = matvec(Rm, P[u])
            shift = (P[u][0] - Ru[0], P[u][1] - Ru[1], P[u][2] - Ru[2])
            motion[g] = (matmul(A, Rm), tuple(a + b for a, b in zip(matvec(A, shift), tr)))
            parent[g] = f
            queue.append(g)
    if len(motion) != len(F):
        raise SystemExit("FAIL  the glued edges do not connect all faces")
    a0, b0, _ = F[0]
    e1 = unit(sub(P[b0], P[a0]))
    e2 = cross(unf.normal[0], e1)
    tris = []
    for f in range(len(F)):
        A, tr = motion[f]
        pts = []
        for w in F[f]:
            x = tuple(p + q for p, q in zip(matvec(A, P[w]), tr))
            d = sub(x, P[a0])
            pts.append((dot(d, e1), dot(d, e2)))
        tris.append(pts)
    return tris, parent


def classify(T, S, tol_exp, TV=None, SV=None, fixed=()):
    """('yes', depth) / ('no', margin) / ('unsure', None).

    TV, SV are the mesh vertices of T and S. A vertex in `fixed` has the same image in both
    triangles (every face on the tree path between them contains it), so the orientation value of
    that image against a line through its own image is exactly 0.
    """
    tol_unit = Decimal(10) ** (-tol_exp)
    all_cut, best_sep = True, None
    for X, Y, XV, YV in ((T, S, TV, SV), (S, T, SV, TV)):
        for k in range(3):
            p, q = X[k], X[(k + 1) % 3]
            ux, uy = q[0] - p[0], q[1] - p[1]
            lu = abs(ux) + abs(uy)
            all_neg, any_pos, sep = True, False, None
            for j, b in enumerate(Y):
                if XV is not None and YV[j] in fixed and YV[j] in (XV[k], XV[(k + 1) % 3]):
                    continue  # the same image as p or q: value exactly 0
                wx, wy = b[0] - p[0], b[1] - p[1]
                val = ux * wy - uy * wx
                tol = tol_unit * (lu + abs(wx) + abs(wy))
                if val > tol:
                    any_pos = True
                if not (val < -tol):
                    all_neg = False
                else:
                    d = -val / lu
                    sep = d if sep is None else min(sep, d)
            if all_neg:
                best_sep = sep if best_sep is None else max(best_sep, sep)
            if not any_pos:
                all_cut = False
    if best_sep is not None:
        return "no", best_sep
    return ("yes", None) if all_cut else ("unsure", None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("forest", type=Path)
    ap.add_argument("--squeeze-log2", type=int, required=True)
    ap.add_argument("--digits", type=int, default=500)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--template-json", type=Path, default=None, help="a variant template (template.json)")
    args = ap.parse_args(argv)

    cut = set(json.loads(args.forest.read_text())["cut_edges"])
    tmpl = None
    if args.template_json:
        from .template import load_json
        tmpl = load_json(args.template_json)
    unf = Unfolder(args.squeeze_log2, args.digits, tmpl)
    glued = check_combinatorics(unf.t, cut)
    print(f"PASS  {len(cut)} cut edges form a rooted forest; {len(glued)} glued edges form a tree of the faces")
    tris, parent = unfold_tree(unf, glued)
    counts = {"yes": 0, "no": 0, "unsure": 0}
    closest = None
    overl = []
    nf = len(tris)
    F = unf.t.faces
    depth = {}
    for f in range(nf):
        d, g = 0, f
        while parent[g] is not None:
            g = parent[g]
            d += 1
        depth[f] = d

    def fixed_vertices(a, b):
        # vertices contained in every face of the tree path from a to b
        path_a, path_b = [a], [b]
        while path_a[-1] != path_b[-1]:
            if depth[path_a[-1]] >= depth[path_b[-1]]:
                path_a.append(parent[path_a[-1]])
            else:
                path_b.append(parent[path_b[-1]])
        common = set(F[a])
        for f in path_a + path_b:
            common &= set(F[f])
        return common

    for a in range(nf):
        for b in range(a + 1, nf):
            if parent.get(a) == b or parent.get(b) == a:
                continue
            v, x = classify(tris[a], tris[b], args.digits - 60, F[a], F[b], fixed_vertices(a, b))
            counts[v] += 1
            if v == "no" and (closest is None or x < closest[0]):
                closest = (x, a, b)
            if v == "yes":
                overl.append((a, b))
    summary = {
        "forest_file": str(args.forest),
        "squeeze_log2": -args.squeeze_log2,
        "digits": args.digits,
        "pairs_tested": sum(counts.values()),
        "overlapping_pairs": counts["yes"],
        "separated_pairs": counts["no"],
        "unsure_pairs": counts["unsure"],
        "closest_separated_pair": None if closest is None else
            {"faces": [closest[1], closest[2]], "margin_log2": float(closest[0].ln() / Decimal(2).ln())},  # Decimal: margins can be below 2^-1074
        "overlapping_examples": overl[:10],
        "kind": "numerical (Python decimal), independent of the C++ code",
    }
    print(json.dumps(summary, indent=1))
    if args.out:
        args.out.write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
