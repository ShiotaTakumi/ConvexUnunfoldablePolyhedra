"""Numerical test of the displacement identity (Lemma 4 of docs/proof.md) on random forests.

Usage:
  PYTHONPATH=python python3 -m durer.identity_selftest --template-json data/cells/cell1/template.json
        [--forests 2] [--squeeze-log2 128] [--digits 300] [--out result.json]

For a rooted forest, a vertex v and faces A, B at v such that the counterclockwise arc X from A
to B does not contain the parent edge of v, Lemma 4 states the exact identity

    U_B(P_v) - U_A(P_v) = sum_{u in W} (exp(-i kappa_u) - 1) E_u ,

where W is the set of vertices hanging from v through X, kappa_u is the total angle defect of u
and its descendants, and E_u is the unfolded edge from u to its parent in the face that follows
that edge counterclockwise around u. Both sides are computed with python decimal from the tree
unfolding of the whole cap (durer.verify_forest.unfold_tree): the left side from the two images of
v, the right side from the images of the edges and from exp(-i delta_x) = product over the faces at
x of exp(i * face angle), taken from dot and cross products in space. The two sides must agree to
the working precision (this is an identity, not a first-order formula).
"""

import argparse
import json
import random
from decimal import Decimal, getcontext
from pathlib import Path

from .firstorder import wilson_forest
from .template import RIM, load_json
from .verify_forest import check_combinatorics, unfold_tree
from .verify_paths import Unfolder, cross, dot, sub


def cmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template-json", required=True)
    ap.add_argument("--forests", type=int, default=2)
    ap.add_argument("--squeeze-log2", type=int, default=128)
    ap.add_argument("--digits", type=int, default=300)
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    getcontext().prec = args.digits
    t = load_json(args.template_json)
    unf = Unfolder(args.squeeze_log2, args.digits, template=t)
    P = unf.P
    n, nf = t.n, len(t.faces)
    one = (Decimal(1), Decimal(0))

    # exp(-i delta_x) for every interior vertex: the product of exp(i angle) over the faces at x
    rot = {}
    for x in range(n):
        if x in RIM:
            continue
        r = one
        for f in range(nf):
            tri = t.faces[f]
            if x not in tri:
                continue
            j = tri.index(x)
            a = sub(P[tri[(j + 1) % 3]], P[x])
            b = sub(P[tri[(j + 2) % 3]], P[x])
            la = dot(a, a).sqrt() * dot(b, b).sqrt()
            c = cross(a, b)
            r = cmul(r, (dot(a, b) / la, dot(c, c).sqrt() / la))
        rot[x] = r

    # fans (counterclockwise) of all vertices
    fans = {}
    for v in range(n):
        mine = [f for f in range(nf) if v in t.faces[f]]

        def step(f):
            tri = t.faces[f]
            q = tri[(tri.index(v) + 2) % 3]
            e = t.edge_id[(min(v, q), max(v, q))]
            other = [g for g in t.edge_faces[e] if g != f]
            return (other[0] if other else None), e

        def back(f):
            tri = t.faces[f]
            p = tri[(tri.index(v) + 1) % 3]
            other = [g for g in t.edge_faces[t.edge_id[(min(v, p), max(v, p))]] if g != f]
            return other[0] if other else None

        start = mine[0]
        if v in RIM:
            while back(start) is not None:
                start = back(start)
        faces, edges = [start], []
        while True:
            g, e = step(faces[-1])
            if g is None:
                break
            edges.append(e)
            if g == start:
                break
            faces.append(g)
        fans[v] = (faces, edges)

    rng = random.Random(args.seed)
    worst = Decimal(0)
    tested = 0
    for it in range(args.forests):
        cut = wilson_forest(t, rng)
        glued = check_combinatorics(t, set(cut))
        tris, _ = unfold_tree(unf, glued)

        def U(f, w):
            return tris[f][t.faces[f].index(w)]

        # rooted forest
        inc = {u: [] for u in range(n)}
        for e in cut:
            if e in t.rim_edges:
                continue
            a, b = t.edges[e]
            inc[a].append((e, b))
            inc[b].append((e, a))
        parent, pedge, children, order = {}, {}, {u: [] for u in range(n)}, list(RIM)
        seen = set(RIM)
        for u in order:
            for e, x in inc[u]:
                if x not in seen:
                    seen.add(x)
                    parent[x], pedge[x] = u, e
                    children[u].append(x)
                    order.append(x)
        sub_rot, E = {}, {}
        for u in reversed(order):
            if u in RIM:
                continue
            r = rot[u]
            for c in children[u]:
                r = cmul(r, sub_rot[c])
            sub_rot[u] = r                      # exp(-i kappa_u)
            p = parent[u]
            g0 = [f for f in range(nf) if u in t.faces[f]
                  and t.faces[f][(t.faces[f].index(u) + 1) % 3] == p][0]
            a, b = U(g0, p), U(g0, u)
            E[u] = (a[0] - b[0], a[1] - b[1])

        def below(u):
            out = [u]
            for x in out:
                out.extend(children[x])
            return out

        for v in range(n):
            faces, edges = fans[v]
            d = len(faces)
            cyclic = v not in RIM
            for ia in range(d):
                for ib in range(d):
                    if ia == ib or (not cyclic and ia > ib):
                        continue
                    arc = [edges[i % d] for i in range(ia, ia + ((ib - ia) % d))]
                    if pedge.get(v) in arc:
                        continue
                    W = []
                    for c in children[v]:
                        if pedge[c] in arc:
                            W.extend(below(c))
                    if not W:
                        continue
                    A, B = faces[ia], faces[ib]
                    ua, ub = U(A, v), U(B, v)
                    lhs = (ub[0] - ua[0], ub[1] - ua[1])
                    rx = ry = Decimal(0)
                    for u in W:
                        k = (sub_rot[u][0] - 1, sub_rot[u][1])
                        term = cmul(k, E[u])
                        rx += term[0]
                        ry += term[1]
                    num = ((lhs[0] - rx) ** 2 + (lhs[1] - ry) ** 2).sqrt()
                    den = (lhs[0] ** 2 + lhs[1] ** 2).sqrt()
                    if den > 0:
                        worst = max(worst, num / den)
                    tested += 1
        print(f"forest {it + 1}: {tested} triples (v, A, B) tested, largest relative difference "
              f"10^{worst.log10():.1f}" if worst > 0 else f"forest {it + 1}: {tested} tested, exact", flush=True)
    out = {"template": args.template_json, "squeeze_log2": -args.squeeze_log2, "digits": args.digits,
           "forests": args.forests, "triples_tested": tested,
           "largest_relative_difference_log10": float(worst.log10()) if worst > 0 else None}
    print(json.dumps(out, indent=1))
    if args.out:
        Path(args.out).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
