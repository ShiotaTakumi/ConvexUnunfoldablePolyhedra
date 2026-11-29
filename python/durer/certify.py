"""Rigorous certificate that clauses force an overlap, for every squeeze 0 < s <= s0 = 2^-K0.

Usage:
  PYTHONPATH=python python3 -m durer.certify --template-json data/cells/cell0/template.json
        --leaves output/proof/leaves.jsonl --seeds output/proof/seeds.jsonl --s0-log2 128
        [--out output/proof/certificate_cell0.json]

This module is self-contained (standard library only, it does not import the code that produced
the clauses) and uses exact arithmetic: rationals (fractions.Fraction) and intervals whose
endpoints are integers at the scale 2^-N, rounded outward by floor and ceiling.

The cap is the graph z = s * zeta(x, y) of a piecewise linear function over the plan; P_u is the
plan position of the vertex u, g_f the gradient of zeta on the face f. The mathematics is in
docs/proof.md; in short, with all quantities defined there:

  c_u    = area of the polygon of the gradients of the faces around u   (exact rational);
           the angle defect at u is delta_u(s) = s^2 c_u (1 - xi), 0 <= xi <= (3/2) G^2 s^2.
  D0     = sigma * J( sum_{u in W known} c_u (P_v - P_u) )              (first-order displacement / s^2)
  R0     = sum_{u not decided by the clause} c_u |P_v - P_u|            (what the clause leaves open)
  e1     = xi * sum_{u in W+} c_u |P_v - P_u| + K Lambda ((1 + eps) K s0^2 / 2 + eps + Phi),
           W+ the vertices that may be in W, K the sum of c_u over W+, Lambda the total plan
           length of the edges with both ends in W+ and v
  eta    = Phi + 2 eps,  eps = s0^2 G^2 / 2,  Phi = 544 eps,  xi = (3/2) G^2 s0^2
A clause is certified when two of the four plan generators g_i, g_j (the edge directions of A at
v and minus those of B) satisfy, with rho = R0 + e1 and t = rho + eta (|D0| + rho):
  (C1) cross(D0, g_j) > t |g_j|          (C2) cross(g_i, D0) > t |g_i|
  (C3) cross(g_i, g_j) > 2 eta |g_i| |g_j|
  (C4) 2 s0^2 (|D0| + rho) |g_i| |g_j| < h (cross(g_i, g_j) - 2 eta |g_i| |g_j|)
where h is the smaller of the heights of A and B over v in the plan. All four are monotone in s0,
so they hold for every 0 < s <= s0.

Clauses:
  leaf  {"v", "A", "B", "X", "tracked", "pattern"}: forests in which the parent edge of v is not in
        X and the tracked vertex u_i hangs from v through X exactly when pattern_i = 1.
  seed  {"faces", "edges"}: forests in which all the edges crossed by the path are glued.
"""

import argparse
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path

N = 4096  # endpoints are integers / 2^N


class Dy:
    """A closed interval [lo, hi] / 2^N that contains the true value."""
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi

    @staticmethod
    def frac(q):
        q = Fraction(q)
        return Dy((q.numerator << N) // q.denominator, -((-q.numerator << N) // q.denominator))

    @staticmethod
    def dyadic(num, bits):
        """num / 2^bits, exactly (bits <= N)."""
        if bits > N:
            raise ValueError("raise N")
        return Dy(num << (N - bits))

    def __add__(self, o):
        return Dy(self.lo + o.lo, self.hi + o.hi)

    def __sub__(self, o):
        return Dy(self.lo - o.hi, self.hi - o.lo)

    def __neg__(self):
        return Dy(-self.hi, -self.lo)

    def __mul__(self, o):
        p = (self.lo * o.lo, self.lo * o.hi, self.hi * o.lo, self.hi * o.hi)
        return Dy(min(p) >> N, -((-max(p)) >> N))

    def div_pos(self, o):
        """self / o for o certainly positive."""
        if o.lo <= 0:
            raise ZeroDivisionError("divisor not certainly positive")
        q = (self.lo << N, self.hi << N)
        cand_lo = min(q[0] // o.lo, q[0] // o.hi)
        cand_hi = max(-((-q[1]) // o.lo), -((-q[1]) // o.hi))
        return Dy(cand_lo, cand_hi)

    def sqrt(self):
        if self.hi < 0:
            raise ValueError("sqrt of a negative interval")
        lo = math.isqrt(max(self.lo, 0) << N)
        hi = math.isqrt(self.hi << N) + 1
        return Dy(lo, hi)

    def abs(self):
        if self.lo >= 0:
            return Dy(self.lo, self.hi)
        if self.hi <= 0:
            return Dy(-self.hi, -self.lo)
        return Dy(0, max(-self.lo, self.hi))

    def gt(self, o):
        """Certainly self > o."""
        return self.lo > o.hi

    def log2(self):
        m = max(abs(self.lo), abs(self.hi))
        return (math.log2(m) - N) if m else float("-inf")


ZERO = Dy(0)


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def norm(a):
    return (a[0] * a[0] + a[1] * a[1]).sqrt()


class Cap:
    """Exact data of one cap (a template.json of data/template or data/cells/cell<k>)."""

    def __init__(self, path):
        d = json.loads(Path(path).read_text())
        self.path = str(path)
        self.rows = [(int(v["X"], 16), int(v["Y"], 16), int(v["H"], 16)) for v in d["vertices"]]
        self.faces = [tuple(f["vertices"]) for f in d["faces"]]
        self.edges = [tuple(e["vertices"]) for e in d["edges"]]
        self.rim = tuple(d["rim"])
        self.n = len(self.rows)
        self.interior = [u for u in range(self.n) if u not in self.rim]
        self.edge_id = {}
        for i, (a, b) in enumerate(self.edges):
            self.edge_id[(a, b)] = self.edge_id[(b, a)] = i
        self.edge_faces = {}
        for f, (a, b, c) in enumerate(self.faces):
            for u, v in ((a, b), (b, c), (c, a)):
                self.edge_faces.setdefault(self.edge_id[(u, v)], []).append(f)
        # exact plan positions (as fractions and as intervals) and heights zeta = -H / 2^312
        self.Pq = [(Fraction(X, 1 << 168), Fraction(Y, 1 << 168)) for X, Y, _ in self.rows]
        self.P = [(Dy.dyadic(X, 168), Dy.dyadic(Y, 168)) for X, Y, _ in self.rows]
        self.zeta = [Fraction(-H, 1 << 312) for _, _, H in self.rows]
        self.checks = []
        self._orientation()
        self._gradients()
        self._fans()
        self._curvature()
        self._lengths()

    def _ok(self, cond, msg):
        if not cond:
            raise SystemExit("FAIL  " + msg)
        self.checks.append(msg)

    def _orientation(self):
        def orient(a, b, c):
            (xa, ya), (xb, yb), (xc, yc) = self.Pq[a], self.Pq[b], self.Pq[c]
            return (xb - xa) * (yc - ya) - (yb - ya) * (xc - xa)
        self.area2 = [orient(*f) for f in self.faces]
        self._ok(all(a > 0 for a in self.area2), "every face is counterclockwise in the plan")

    def _gradients(self):
        self.grad = []
        for (a, b, c), D in zip(self.faces, self.area2):
            (xa, ya), (xb, yb), (xc, yc) = self.Pq[a], self.Pq[b], self.Pq[c]
            za, zb, zc = self.zeta[a], self.zeta[b], self.zeta[c]
            self.grad.append((((zb - za) * (yc - ya) - (zc - za) * (yb - ya)) / D,
                              ((zc - za) * (xb - xa) - (zb - za) * (xc - xa)) / D))
        self.G2 = max(gx * gx + gy * gy for gx, gy in self.grad)

    def _fans(self):
        """fan[v] = (faces counterclockwise, edges; edges[i] lies between faces[i] and faces[i+1])."""
        self.fan = {}
        for v in range(self.n):
            mine = [f for f in range(len(self.faces)) if v in self.faces[f]]

            def step(f):  # the face after f counterclockwise around v, and the edge crossed
                tri = self.faces[f]
                q = tri[(tri.index(v) + 2) % 3]
                e = self.edge_id[(v, q)]
                other = [g for g in self.edge_faces[e] if g != f]
                return (other[0] if other else None), e

            def back(f):
                tri = self.faces[f]
                p = tri[(tri.index(v) + 1) % 3]
                other = [g for g in self.edge_faces[self.edge_id[(v, p)]] if g != f]
                return other[0] if other else None

            start = mine[0]
            if v in self.rim:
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
            if sorted(faces) != sorted(mine):
                raise SystemExit(f"FAIL  the faces at vertex {v} do not form one fan")
            cyclic = v not in self.rim
            if cyclic != (len(edges) == len(faces)):
                raise SystemExit(f"FAIL  fan at {v}: closed/open does not match interior/rim")
            self.fan[v] = (faces, edges, cyclic)
        self.checks.append("the faces at every vertex form one fan (closed at interior vertices, open on the rim)")

    def _curvature(self):
        """c_u = area of the gradient polygon; the polygon must be strictly convex, counterclockwise."""
        self.c = {}
        for u in self.interior:
            g = [self.grad[f] for f in self.fan[u][0]]
            k = len(g)
            for i in range(k):
                p, q = g[i], g[(i + 1) % k]
                for j in range(k):
                    if j in (i, (i + 1) % k):
                        continue
                    r = g[j]
                    if (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]) <= 0:
                        raise SystemExit(f"FAIL  gradient polygon of vertex {u} is not strictly convex")
            area2 = sum(g[i][0] * g[(i + 1) % k][1] - g[i][1] * g[(i + 1) % k][0] for i in range(k))
            if area2 <= 0:
                raise SystemExit(f"FAIL  gradient polygon of vertex {u} has area <= 0")
            self.c[u] = area2 / 2
        self.checks.append("the gradients of the faces around every interior vertex form a strictly convex "
                           "counterclockwise polygon (so the cap is strictly convex at the vertex)")
        self.K_tot = sum(self.c.values())
        self.cD = {u: Dy.frac(q) for u, q in self.c.items()}

    def _lengths(self):
        lam = ZERO
        self.elen = {}
        for (a, b) in self.edges:
            if a in self.rim and b in self.rim:
                continue
            self.elen[(a, b)] = norm(vsub(self.P[a], self.P[b]))
            lam = lam + self.elen[(a, b)]
        self.Lambda = Dy(lam.hi)  # an upper bound of the total plan length of the interior edges
        # weights c_u |P_v - P_u| for all pairs
        self.w = {}
        for v in range(self.n):
            for u in self.interior:
                if u != v:
                    self.w[(v, u)] = self.cD[u] * norm(vsub(self.P[v], self.P[u]))

    # ---- geometry of a pair of faces at v ---------------------------------------------------------

    def arcs(self, v, A, B):
        """Edge sets of the arcs from A to B around v: {-1: counterclockwise arc, +1: clockwise arc}."""
        faces, edges, cyclic = self.fan[v]
        ia, ib = faces.index(A), faces.index(B)
        d = len(faces)
        out = {}
        if cyclic:
            out[-1] = frozenset(edges[i % d] for i in range(ia, ia + ((ib - ia) % d)))
            out[+1] = frozenset(edges[i % d] for i in range(ib, ib + ((ia - ib) % d)))
        elif ia < ib:
            out[-1] = frozenset(edges[ia:ib])
        else:
            out[+1] = frozenset(edges[ib:ia])
        return out

    def generators(self, v, A, B):
        gens = []
        for f, sign in ((A, 1), (B, -1)):
            tri = self.faces[f]
            j = tri.index(v)
            for w in (tri[(j + 1) % 3], tri[(j + 2) % 3]):
                r = vsub(self.P[w], self.P[v])
                gens.append(r if sign > 0 else (-r[0], -r[1]))
        return gens

    def height(self, v, f):
        """A lower bound of the plan height of the face f over its vertex v."""
        tri = self.faces[f]
        j = tri.index(v)
        p, q = tri[(j + 1) % 3], tri[(j + 2) % 3]
        return Dy.frac(self.area2[f]).div_pos(norm(vsub(self.P[q], self.P[p])))


class Certifier:
    def __init__(self, cap, K0):
        self.cap = cap
        self.K0 = K0
        s2 = Fraction(1, 1 << (2 * K0))
        eps = s2 * cap.G2 / 2
        if eps > Fraction(1, 2):
            raise SystemExit("s0 too large for the bounds (eps > 1/2)")
        self.s2_q, self.eps_q = s2, eps
        self._cache = {}
        self.s2 = Dy.frac(s2)
        self.eps = Dy.frac(eps)
        self.Phi = Dy.frac(544 * eps)
        self.eta = Dy.frac(546 * eps)
        self.xi = Dy.frac(Fraction(3, 2) * cap.G2 * s2)
        ktot = Dy.frac(cap.K_tot)
        self.E2n = ktot * cap.Lambda * (Dy.frac((1 + eps) * cap.K_tot * s2 / 2) + self.eps + self.Phi)
        self.S = {}
        for v in range(cap.n):
            tot = ZERO
            for u in cap.interior:
                if u != v:
                    tot = tot + cap.w[(v, u)]
            self.S[v] = tot

    def _bounds(self, v, wmax):
        """(xi-term, E2 / s^2) for clauses whose enclosed set W is contained in wmax:
        xi * sum_{u in wmax} c_u |P_v - P_u|  and  K_W Lambda_W ((1 + eps) K_W s0^2 / 2 + eps + Phi),
        with K_W the sum of c_u over wmax and Lambda_W the total plan length of the edges with both
        ends in wmax + {v} (the forest path from a vertex of W up to v stays in W + {v})."""
        cap = self.cap
        key = (v, frozenset(wmax))
        if key in self._cache:
            return self._cache[key]
        inside = set(wmax) | {v}
        kq = sum(cap.c[u] for u in wmax)
        lam = ZERO
        for (a, b) in cap.edges:
            if a in inside and b in inside:
                lam = lam + cap.elen[(a, b)]
        sv = ZERO
        for u in wmax:
            sv = sv + cap.w[(v, u)]
        kw = Dy.frac(kq)
        e2 = kw * Dy(lam.hi) * (Dy.frac((1 + self.eps_q) * kq * self.s2_q / 2) + self.eps + self.Phi)
        out = (self.xi * sv, e2)
        self._cache[key] = out
        return out

    def decide(self, v, A, B, sigma, known, open_set):
        """known: vertices certainly in W; open_set: vertices that may or may not be in W.
        Returns (certified, info)."""
        cap = self.cap
        sx, sy = ZERO, ZERO
        for u in known:
            d = vsub(cap.P[v], cap.P[u])
            sx = sx + cap.cD[u] * d[0]
            sy = sy + cap.cD[u] * d[1]
        # J(x, y) = (-y, x), times sigma
        D = (-sy, sx) if sigma > 0 else (sy, -sx)
        R0 = ZERO
        for u in open_set:
            R0 = R0 + cap.w[(v, u)]
        xi_term, e2 = self._bounds(v, list(known) + list(open_set))
        e1 = xi_term + e2
        rho = Dy((R0 + e1).hi)
        nD = Dy(norm(D).hi)
        t = Dy((rho + self.eta * (nD + rho)).hi)
        gens = cap.generators(v, A, B)
        norms = [Dy(norm(g).hi) for g in gens]
        h = min(cap.height(v, A).lo, cap.height(v, B).lo)
        h = Dy(h)
        two = Dy.dyadic(2, 0)
        best = None
        for i in range(4):
            for j in range(4):
                if i == j:
                    continue
                cr = cross(gens[i], gens[j])
                nn = norms[i] * norms[j]
                c3 = cr - two * self.eta * nn
                if not c3.lo > 0:
                    continue
                m1 = cross(D, gens[j]) - t * norms[j]
                m2 = cross(gens[i], D) - t * norms[i]
                m4 = h * c3 - two * self.s2 * (nD + rho) * nn
                if m1.lo > 0 and m2.lo > 0 and m4.lo > 0:
                    # slack: smallest of the two normalized margins, relative to |D0|
                    # (informative) log2 of the smaller normalized margin relative to |D0|
                    a1 = math.log2(cross(D, gens[j]).lo) + N - math.log2(norms[j].hi) - math.log2(nD.hi)
                    a2 = math.log2(cross(gens[i], D).lo) + N - math.log2(norms[i].hi) - math.log2(nD.hi)
                    # ... and of the smaller slack that is left after subtracting t
                    b1 = math.log2(m1.lo) + N - math.log2(norms[j].hi) - math.log2(nD.hi)
                    b2 = math.log2(m2.lo) + N - math.log2(norms[i].hi) - math.log2(nD.hi)
                    info = {"pair": [i, j], "margin_over_D_log2": round(min(a1, a2), 2),
                            "slack_over_D_log2": round(min(b1, b2), 2),
                            "t_over_D_log2": round(t.log2() - nD.log2(), 2),
                            "rho_over_D_log2": round(rho.log2() - nD.log2(), 2) if rho.hi > 0 else None,
                            "D_log2": round(nD.log2(), 2)}
                    if best is None or info["margin_over_D_log2"] > best["margin_over_D_log2"]:
                        best = info
        return (best is not None), best

    # ---- clauses -------------------------------------------------------------------------------

    def leaf(self, L):
        cap = self.cap
        v, A, B = L["v"], L["A"], L["B"]
        if v in cap.rim or v not in cap.faces[A] or v not in cap.faces[B] or A == B:
            return False, {"reason": "not two faces at an interior vertex"}
        X = frozenset(L["X"])
        sigma = [s for s, arc in cap.arcs(v, A, B).items() if arc == X]
        if len(sigma) != 1:
            return False, {"reason": "X is not an arc from A to B"}
        tracked, pattern = L["tracked"], L["pattern"]
        if len(tracked) != len(pattern) or len(set(tracked)) != len(tracked) or v in tracked:
            return False, {"reason": "bad tracked list"}
        if any(u not in cap.interior for u in tracked):
            return False, {"reason": "tracked vertex on the rim"}
        known = [u for u, p in zip(tracked, pattern) if p]
        open_set = [u for u in cap.interior if u != v and u not in tracked]
        return self.decide(v, A, B, sigma[0], known, open_set)

    def seed(self, S):
        cap = self.cap
        faces, crossed = S["faces"], S["edges"]
        if len(faces) < 2 or len(crossed) != len(faces) - 1 or len(set(faces)) != len(faces):
            return False, {"reason": "bad path"}
        for f, g, e in zip(faces, faces[1:], crossed):
            if sorted(cap.edge_faces[e]) != sorted((f, g)):
                return False, {"reason": "consecutive faces do not share the given edge"}
        A, B = faces[0], faces[-1]
        shared = [v for v in cap.faces[A] if v in cap.faces[B]]
        cset = set(crossed)
        tried = []
        for v in shared:
            # I = vertices that cannot reach a root other than v without v and without crossing the path
            adj = {u: [] for u in range(cap.n)}
            for e, (a, b) in enumerate(cap.edges):
                if e in cset or a == v or b == v:
                    continue
                adj[a].append(b)
                adj[b].append(a)
            seen = {r for r in cap.rim if r != v}
            stack = list(seen)
            while stack:
                u = stack.pop()
                for x in adj[u]:
                    if x not in seen:
                        seen.add(x)
                        stack.append(x)
            inside = [u for u in range(cap.n) if u not in seen and u != v]
            if not inside:
                tried.append({"v": v, "reason": "nothing enclosed"})
                continue
            if any(u in cap.rim for u in inside):
                tried.append({"v": v, "reason": "a rim vertex is enclosed"})
                continue
            # The arc X from A to B must consist of the uncrossed edges from v into the enclosed
            # set and of edges crossed by the path (those are glued, so nothing hangs through them
            # and none of them is the parent edge of v).
            XI = frozenset(cap.edge_id[(v, u)] for u in inside if (v, u) in cap.edge_id) - cset
            sigma = [s for s, arc in cap.arcs(v, A, B).items() if XI <= arc and (arc - XI) <= cset]
            if len(sigma) != 1 or not XI:
                tried.append({"v": v, "reason": "the edges into the enclosed set do not fill an arc from A to B"})
                continue
            ok, info = self.decide(v, A, B, sigma[0], inside, [])
            if ok:
                info.update({"v": v, "W": len(inside), "shared": len(shared)})
                return True, info
            tried.append({"v": v, "reason": "inequalities not certified", "W": len(inside)})
        return False, {"shared": len(shared), "tried": tried}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template-json", required=True)
    ap.add_argument("--leaves", default=None)
    ap.add_argument("--seeds", default=None)
    ap.add_argument("--s0-log2", type=int, required=True, help="K0: certify for all 0 < s <= 2^-K0")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    cap = Cap(args.template_json)
    cert = Certifier(cap, args.s0_log2)
    out = {
        "template": args.template_json, "template_sha256": sha256(args.template_json),
        "s0_log2": -args.s0_log2, "interval_bits": N,
        "exact_checks": cap.checks,
        "G2": float(cap.G2), "K_tot_log2": round(math.log2(float(cap.K_tot)), 4),
        "Lambda": round(cap.Lambda.hi / (1 << N), 6),
        "eta_log2": round(cert.eta.log2(), 2), "xi_log2": round(cert.xi.log2(), 2),
        "E2_over_s2_log2": round(cert.E2n.log2(), 2),
    }
    all_ok = True
    for name, path, fn in (("leaves", args.leaves, cert.leaf), ("seeds", args.seeds, cert.seed)):
        if not path:
            continue
        items = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
        ok, failed, worst, tight = 0, [], None, None
        for idx, it in enumerate(items):
            good, info = fn(it)
            if good:
                ok += 1
                gap = info["margin_over_D_log2"]
                if worst is None or gap < worst[0]:
                    worst = (gap, idx)
                if tight is None or info["slack_over_D_log2"] < tight[0]:
                    tight = (info["slack_over_D_log2"], idx)
            else:
                failed.append({"index": idx, **(info or {})})
        all_ok = all_ok and not failed
        out[name] = {"file": path, "sha256": sha256(path), "total": len(items), "certified": ok,
                     "not_certified": len(failed), "failed": failed[:50],
                     "smallest_margin_over_D_log2": worst[0] if worst else None,
                     "smallest_margin_index": worst[1] if worst else None,
                     "smallest_slack_over_D_log2": tight[0] if tight else None,
                     "smallest_slack_index": tight[1] if tight else None}
        print(f"{name}: {ok} / {len(items)} certified for all 0 < s <= 2^-{args.s0_log2}"
              + (f"; smallest margin/|D0| = 2^{worst[0]}, smallest slack/|D0| = 2^{tight[0]}" if worst else ""))
    out["all_certified"] = all_ok
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    if not all_ok:
        raise SystemExit(1)
    return out


if __name__ == "__main__":
    main()
