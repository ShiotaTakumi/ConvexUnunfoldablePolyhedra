"""Abstract game: skeleton vertices with weights, gadgets on edges; does every skeleton forest die?

Model (dominance): each skeleton vertex v has a parent among its neighbours (rim corners or
skeleton vertices); at v, each child branch b with centre y_b (its heaviest vertex, by moment as
seen from v) must have a heavier cut (parent, or a branch with a heavier centre) within
270 + w_b degrees counterclockwise and 270 - w_b clockwise, w_b = angle from the ray of the child
to the direction of y_b. A gadget on the edge v-T (lighter than every skeleton vertex) is opened
if parent(v) = T; otherwise it is dead when, seen as a leaf in the direction of T, it has no
heavier cut within 270 degrees on one side (cuts: the parent, the skeleton children, and the
heavier gadgets of v that were accepted). A forest with a dead gadget is killed.
"""
import math, itertools

def ang(p, q):
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 360.0

def ccw(a, b):
    return (b - a) % 360.0

class Game:
    def __init__(self, pos, nbrs, moment):
        """pos: name -> (x, y) (corners included); nbrs: skeleton vertex -> list of neighbours;
        moment(v, u): heaviness of u as seen from v (larger = heavier)."""
        self.pos, self.nbrs, self.moment = pos, nbrs, moment
        self.S = list(nbrs)
        self.forests = self._forests()

    def d(self, v, u):
        return ang(self.pos[v], self.pos[u])

    def _forests(self):
        S = self.S
        out = []
        for choice in itertools.product(*[self.nbrs[v] for v in S]):
            par = dict(zip(S, choice))
            ok = True
            for v in S:           # no cycles
                seen, u = set(), v
                while u in par:
                    if u in seen:
                        ok = False
                        break
                    seen.add(u)
                    u = par[u]
                if not ok:
                    break
            if ok and self._valid(par):
                out.append(par)
        return out

    def _sub(self, par, v):
        out, todo = [], [v]
        while todo:
            u = todo.pop()
            out.append(u)
            todo.extend(c for c in self.S if par.get(c) == u)
        return out

    def cuts(self, par, v):
        """(direction, heaviness) of the cuts at v: parent first (infinitely heavy), then children."""
        res = [(self.d(v, par[v]), float("inf"), None)]
        for c in self.S:
            if par.get(c) == v:
                sub = self._sub(par, c)
                y = max(sub, key=lambda u: self.moment(v, u))
                w = (self.d(v, y) - self.d(v, c) + 180.0) % 360.0 - 180.0
                res.append((self.d(v, c), self.moment(v, y), w))
        return res

    def _valid(self, par):
        for v in self.S:
            cs = self.cuts(par, v)
            for (a, h, w) in cs[1:]:
                if abs(w) > 90.0:
                    return False
                heavier = [b for (b, hh, _) in cs if hh > h]
                tp = min(ccw(a, b) for b in heavier)
                tm = min(ccw(b, a) for b in heavier)
                if tp > 270.0 + w or tm > 270.0 - w:
                    return False
        return True

    def killed_by(self, par, v, gadgets):
        """gadgets: ordered list of targets T (heaviest first) on edges v-T. True if one is dead."""
        dirs = [a for (a, _, _) in self.cuts(par, v)]
        for T in gadgets:
            if isinstance(T, tuple):           # (direction in degrees, target that opens it or None)
                g, opener = T
                if opener is not None and par[v] == opener:
                    continue
            else:
                if par[v] == T:
                    continue                   # opened
                g = self.d(v, T)
            tp = min(ccw(g, b) if abs(ccw(g, b)) > 1e-9 else 360.0 for b in dirs)
            tm = min(ccw(b, g) if abs(ccw(b, g)) > 1e-9 else 360.0 for b in dirs)
            # a cut in exactly the same direction (T is a child of v): the gadget sits beside it
            if any(abs(ccw(g, b)) < 1e-9 for b in dirs):
                tp = min(tp, 0.0)
            if tp > 270.0 or tm > 270.0:
                return True
            dirs.append(g)
        return False

    def solve(self, max_per_vertex=2, cost_seal=1, cost_gadget=7):
        """Cheapest choice of gadgets killing every forest: (cost, {v: [targets]}) or None."""
        F = self.forests
        n = len(F)
        if n == 0:
            return (0, {})
        full = (1 << n) - 1
        options = {}
        for v in self.S:
            opts = [((), 0, 0)]
            for m in range(1, max_per_vertex + 1):
                for gl in itertools.permutations(self.nbrs[v], m):
                    mask = 0
                    for i, par in enumerate(F):
                        if self.killed_by(par, v, gl):
                            mask |= 1 << i
                    if mask:
                        opts.append((gl, mask, cost_seal + cost_gadget * m))
            # drop dominated options
            keep = []
            for o in opts:
                if not any((p[1] | o[1]) == p[1] and p[2] <= o[2] and p is not o and (p[1] != o[1] or p[2] < o[2] or opts.index(p) < opts.index(o)) for p in opts):
                    keep.append(o)
            options[v] = keep
        best = [None]

        def rec(i, mask, cost, pick):
            if best[0] is not None and cost >= best[0][0]:
                return
            if i == len(self.S):
                if mask == full:
                    best[0] = (cost, dict(pick))
                return
            v = self.S[i]
            for gl, m, c in options[v]:
                pick.append((v, gl))
                rec(i + 1, mask | m, cost + c, pick)
                pick.pop()

        rec(0, 0, 0, [])
        return best[0]
