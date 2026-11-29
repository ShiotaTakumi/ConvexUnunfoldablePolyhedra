"""What makes faces overlap: compare a first-order prediction with the real development.

Usage:
  PYTHONPATH=python python3 -m durer.mechanism [--squeeze-log2 64] [--digits 560] [--forests 40]
                                               [--seed 1] [--all-pairs] [--out FILE]

Prediction (first order in the squared height). Cut the cap along a rooted forest. For a cut
edge e = (a, b), with b the endpoint away from the rim, let S be the subtree hanging below e
(b and everything below it). The two faces on both sides of e are joined in the unfolding by the
tree path that goes around S, so one of them is placed as its ordinary neighbor position rotated
by kappa_S = (sum of the angle defects of S) about c_S = (defect-weighted centroid of S). A
rotation about c_S moves the copy of e towards the other face exactly on the part of e that lies
beyond the foot of c_S, counted from b back to a. Hence:
    the two faces at e overlap   <=>   (c_S - b) . (b - a) < 0
(the centroid lies on a's side of the line through b perpendicular to e). For a leaf b, c_S = b:
the cut only opens a wedge of angle delta_b at b, no overlap.

The script draws uniformly random rooted forests (Wilson's algorithm on the template graph with
the rim contracted), unfolds each one in decimal arithmetic (durer.verify_forest), and compares,
for every cut interior edge, the prediction with the real overlap of its two faces. With
--all-pairs it also tests every pair of faces and sorts the overlapping pairs by what they share
(an edge, a vertex, nothing). Numerical (decimal), not interval arithmetic.
"""

import argparse
import json
import math
import random
from collections import Counter
from decimal import Decimal, getcontext
from pathlib import Path

from .template import load, load_json
from .verify_forest import classify, unfold_tree
from .verify_paths import Unfolder, cross, dot, sub


def angle_defects(unf):
    """Angle defect of every interior vertex: delta = -arg(prod of e^{i theta}) over its faces,
    with e^{i theta} = (u.w + i |u x w|) / (|u| |w|). Small, so arg = atan(Im/Re) ~ t - t^3/3."""
    t, P = unf.t, unf.P
    faces_at = {v: [] for v in range(t.n)}
    for f in t.faces:
        for v in f:
            faces_at[v].append(f)
    out = {}
    for v in range(3, t.n):
        re, im = Decimal(1), Decimal(0)
        for f in faces_at[v]:
            j = f.index(v)
            u = sub(P[f[(j + 1) % 3]], P[v])
            w = sub(P[f[(j + 2) % 3]], P[v])
            cr = cross(u, w)
            s = dot(cr, cr).sqrt()
            c = dot(u, w)
            norm = (dot(u, u) * dot(w, w)).sqrt()
            zr, zi = c / norm, s / norm
            re, im = re * zr - im * zi, re * zi + im * zr
        # the product is e^{i (2 pi - delta)} = e^{-i delta}
        x = -im / re
        out[v] = x - x * x * x / 3 + x ** 5 / 5
        if re <= 0:
            raise ValueError("angle defect too large for the small-angle formula")
    return out


def wilson_forest(t, rng):
    """Uniform random rooted forest: cut edges of a uniform spanning tree of G with the rim
    contracted (rim edges 0-1 and 0-2 included, as in the rest of the repository)."""
    inc = {v: [] for v in range(t.n)}
    for e, (u, v) in enumerate(t.edges):
        if e in t.rim_edges:
            continue
        inc[u].append((e, v))
        inc[v].append((e, u))
    root = lambda v: 0 if v < 3 else v
    in_tree = {0}
    nxt = {}
    for start in range(3, t.n):
        u = start
        while root(u) not in in_tree:
            e, x = rng.choice(inc[u])
            nxt[u] = (e, x)
            u = root(x)
        u = start
        while root(u) not in in_tree:
            in_tree.add(u)
            e, x = nxt[u]
            u = root(x)
    cut = {nxt[u][0] for u in range(3, t.n)}
    e01, e12, e02 = t.rim_edges
    return cut | {e01, e02}


def rooted(t, cut):
    """parent edge and children of every vertex in the forest (rim vertices are roots)."""
    children = {v: [] for v in range(t.n)}
    parent = {}
    seen = {0, 1, 2}
    queue = [0, 1, 2]
    for u in queue:
        for e, (x, y) in enumerate(t.edges):
            if e not in cut or e in t.rim_edges or u not in (x, y):
                continue
            w = y if x == u else x
            if w in seen:
                continue
            seen.add(w)
            parent[w] = (e, u)
            children[u].append(w)
            queue.append(w)
    return parent, children


def subtree(children, b):
    out = [b]
    for x in out:
        out.extend(children[x])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--squeeze-log2", type=int, default=64)
    ap.add_argument("--digits", type=int, default=560)
    ap.add_argument("--forests", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--all-pairs", action="store_true")
    ap.add_argument("--template-json", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)

    t = load_json(args.template_json) if args.template_json else load("lean")
    unf = Unfolder(args.squeeze_log2, args.digits, t)
    delta = angle_defects(unf)
    X = {v: Decimal(t.rows[v][0]) / Decimal(2) ** 168 for v in range(t.n)}
    Y = {v: Decimal(t.rows[v][1]) / Decimal(2) ** 168 for v in range(t.n)}
    rng = random.Random(args.seed)

    # faces around every interior vertex, counterclockwise, and the edge between fan[k] and fan[k+1]
    fans, fan_edges = {}, {}
    for v in range(3, t.n):
        f0 = next(f for f in range(len(t.faces)) if v in t.faces[f])
        fan, edges_ = [f0], []
        f = f0
        while True:
            tri = t.faces[f]
            j = tri.index(v)
            w = tri[(j + 2) % 3]                    # edge w -> v, crossed going counterclockwise
            e = t.edge_id[(min(v, w), max(v, w))]
            g = [h for h in t.edge_faces[e] if h != f][0]
            edges_.append(e)
            if g == f0:
                break
            fan.append(g)
            f = g
        fans[v], fan_edges[v] = fan, edges_

    def wedge_dirs(v, f):
        tri = t.faces[f]
        j = tri.index(v)
        p, q = tri[(j + 1) % 3], tri[(j + 2) % 3]
        return [(X[p] - X[v], Y[p] - Y[v]), (X[q] - X[v], Y[q] - Y[v])]

    def wedge_overlap(v, A, B, dx, dy):
        """Does wedge B at v, translated by a small multiple of (dx, dy), overlap wedge A at v?
        True iff (dx, dy) lies in the open convex cone spanned by A's and -B's directions.
        Exact sign tests in decimal (the wedges can be far thinner than double precision)."""
        vecs = wedge_dirs(v, A) + [(-x, -y) for x, y in wedge_dirs(v, B)]
        cr = lambda p, q: p[0] * q[1] - p[1] * q[0]
        lo = [w for w in vecs if all(cr(w, u) >= 0 for u in vecs)]   # every other ray counterclockwise of it
        hi = [w for w in vecs if all(cr(u, w) >= 0 for u in vecs)]   # every other ray clockwise of it
        if not lo or not hi:
            return "yes"   # not a pointed cone (should not happen for disjoint wedges)
        D = (dx, dy)
        return "yes" if cr(lo[0], D) > 0 and cr(D, hi[0]) > 0 else "no"

    confusion = Counter()      # (predicted, actual) for the two faces of every cut edge
    dominant = Counter()       # (dominant-vertex rule, actual)
    vconf = Counter()          # vertex-type: (sign convention, predicted, actual)
    vfail = []
    culprit = Counter()        # for overlapping cut edges: the dominant vertex of the subtree
    ratios = []
    by_type = Counter()        # overlapping pairs by what the two faces share
    vertex_of = Counter()      # for pairs sharing only a vertex: which vertex
    examples = []
    tol = args.digits - 60
    for it in range(args.forests):
        cut = wilson_forest(t, rng)
        glued = [e for e in range(len(t.edges)) if e not in cut and e not in t.rim_edges]
        tris, tparent = unfold_tree(unf, glued)
        depth = {}
        for f in range(len(tris)):
            d, g = 0, f
            while tparent[g] is not None:
                g = tparent[g]
                d += 1
            depth[f] = d

        def fixed(a, b):
            pa, pb = [a], [b]
            while pa[-1] != pb[-1]:
                if depth[pa[-1]] >= depth[pb[-1]]:
                    pa.append(tparent[pa[-1]])
                else:
                    pb.append(tparent[pb[-1]])
            common = set(t.faces[a])
            for f in pa + pb:
                common &= set(t.faces[f])
            return common

        def overlaps(a, b):
            v, _ = classify(tris[a], tris[b], tol, t.faces[a], t.faces[b], fixed(a, b))
            return v

        parent, children = rooted(t, cut)
        for b, (e, a) in parent.items():
            S = subtree(children, b)
            k = sum(delta[u] for u in S)
            cx = sum(delta[u] * X[u] for u in S) / k
            cy = sum(delta[u] * Y[u] for u in S) / k
            proj = (cx - X[b]) * (X[b] - X[a]) + (cy - Y[b]) * (Y[b] - Y[a])
            if len(S) == 1 or abs(proj) < Decimal(10) ** (-(args.digits - 100)):
                proj = Decimal(0)   # a leaf: the centroid is b itself
            predicted = proj < 0
            f, g = t.edge_faces[e]
            actual = overlaps(f, g)
            confusion[(predicted, actual)] += 1
            # dominant-vertex rule: the term delta_u (u - b) of largest size decides the sign
            if len(S) > 1:
                terms = sorted(((delta[u] * ((X[u] - X[b]) ** 2 + (Y[u] - Y[b]) ** 2).sqrt(), u) for u in S if u != b),
                               reverse=True)
                u = terms[0][1]
                rule = (X[u] - X[b]) * (X[b] - X[a]) + (Y[u] - Y[b]) * (Y[b] - Y[a]) < 0
                ratio = terms[0][0] / terms[1][0] if len(terms) > 1 and terms[1][0] > 0 else None
                dominant[(rule, actual)] += 1
                if ratio is not None:
                    ratios.append(float(ratio).bit_length() if False else math.log2(float(ratio)))
                if (actual == "yes") and len(S) > 1:
                    culprit[t.names[u] + (" (b)" if u == b else "")] += 1
            else:
                dominant[(False, actual)] += 1
            if predicted != (actual == "yes") and len(examples) < 10:
                examples.append({"forest": it, "edge": e, "a": a, "b": b, "subtree_size": len(S),
                                 "proj_sign": int(proj > 0) - int(proj < 0), "actual": actual})
        if args.all_pairs:
            nf = len(tris)
            # first-order prediction for every pair sharing exactly one interior vertex
            for v in range(3, t.n):
                fan = fans[v]
                d = len(fan)
                pe = parent[v][0]
                for i in range(d):
                    for j in range(i + 1, d):
                        A, B = fan[i], fan[j]
                        if len(set(t.faces[A]) & set(t.faces[B])) != 1:
                            continue
                        arc1 = [fan_edges[v][k] for k in range(i, j)]            # A -> B counterclockwise
                        arc2 = [fan_edges[v][k % d] for k in range(j, i + d)]    # B -> A counterclockwise
                        if pe in arc1:
                            arc, A0, B0 = arc2, B, A     # counterclockwise from A0 to B0 without the parent edge
                        else:
                            arc, A0, B0 = arc1, A, B
                        kids = [e for e in arc if e in cut]
                        actual = overlaps(A, B)
                        if not kids:
                            vconf[("same-sector", actual)] += 1
                            continue
                        K = Decimal(0); MX = Decimal(0); MY = Decimal(0)
                        for e in kids:
                            x, y = t.edges[e]
                            bb = y if x == v else x
                            for u in subtree(children, bb):
                                K += delta[u]; MX += delta[u] * X[u]; MY += delta[u] * Y[u]
                        cxk, cyk = MX / K, MY / K
                        # displacement of B0 near v: +-K J(v - C), J = rotation by +90 degrees
                        jx, jy = -(Y[v] - cyk), (X[v] - cxk)
                        for sign in (1, -1):
                            pred = wedge_overlap(v, A0, B0, sign * jx, sign * jy)
                            vconf[(sign, pred, actual)] += 1
                            if sign == -1 and pred != actual and len(vfail) < 40:
                                arc_faces = (j - i) if arc is arc1 else (d - (j - i))
                                vfail.append({"v": t.names[v], "kids": len(kids), "arc_faces": arc_faces,
                                              "pred": pred, "actual": actual,
                                              "A0": A0, "B0": B0,
                                              "kid_subtree_sizes": [len(subtree(children, (lambda x, y: y if x == v else x)(*t.edges[e]))) for e in kids]})
            for p in range(nf):
                for q in range(p + 1, nf):
                    if tparent.get(p) == q or tparent.get(q) == p:
                        continue
                    if overlaps(p, q) != "yes":
                        continue
                    shared = set(t.faces[p]) & set(t.faces[q])
                    kind = {2: "edge", 1: "vertex", 0: "none"}[len(shared)]
                    by_type[kind] += 1
                    if kind == "vertex":
                        vertex_of[t.names[next(iter(shared))]] += 1
        print(f"forest {it + 1}/{args.forests}: edge tests so far {dict(confusion)}", flush=True)

    total = sum(confusion.values())
    agree = confusion[(True, "yes")] + confusion[(False, "no")]
    summary = {
        "squeeze_log2": -args.squeeze_log2, "digits": args.digits, "forests": args.forests, "seed": args.seed,
        "edge_tests": total,
        "agree": agree,
        "predicted_overlap_and_overlap": confusion[(True, "yes")],
        "predicted_no_and_no": confusion[(False, "no")],
        "predicted_overlap_but_no": confusion[(True, "no")],
        "predicted_no_but_overlap": confusion[(False, "yes")],
        "unsure": confusion[(True, "unsure")] + confusion[(False, "unsure")],
        "disagreements": examples,
        "dominant_rule_agree": dominant[(True, "yes")] + dominant[(False, "no")],
        "dominant_rule_disagree": dominant[(True, "no")] + dominant[(False, "yes")],
        "dominance_log2_ratio_quantiles": (sorted(ratios)[::max(1, len(ratios) // 10)] if ratios else []),
        "overlapping_cut_edges_by_dominant_vertex": dict(culprit.most_common(15)),
        "kind": "numerical (Python decimal); prediction from plan positions and angle defects",
    }
    if args.all_pairs:
        summary["vertex_type_prediction"] = {str(k): v for k, v in sorted(vconf.items(), key=str)}
        summary["vertex_type_failures"] = vfail
        summary["overlapping_pairs_by_shared"] = dict(by_type)
        summary["vertex_pairs_by_vertex"] = dict(vertex_of.most_common())
    print(json.dumps(summary, indent=1))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
