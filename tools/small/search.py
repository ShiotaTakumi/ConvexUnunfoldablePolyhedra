"""Search small skeletons for which a few gadgets kill every skeleton forest (abstract model)."""
import sys, math, itertools, random, json
from multiprocessing import Pool
sys.path.insert(0, "tools/small")
from game import Game, ang, ccw

CORN = {"X": (0.0, 0.0), "U": (1.0, 0.0), "Y": (0.0, 1.0)}
EPS = 1e-3

def orient(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])

def stacked(pos, order):
    faces = [("X", "U", "Y")]
    for v in order:
        p = pos[v]
        for i, (a, b, c) in enumerate(faces):
            if orient(pos[a], pos[b], p) > 0 and orient(pos[b], pos[c], p) > 0 and orient(pos[c], pos[a], p) > 0:
                faces[i] = (a, b, v)
                faces += [(b, c, v), (c, a, v)]
                break
        else:
            return None
    nbrs = {v: [] for v in order}
    for f in faces:
        for i in range(3):
            v, u, w = f[i], f[(i+1) % 3], f[(i+2) % 3]
            if v in nbrs:
                for x in (u, w):
                    if x not in nbrs[v]:
                        nbrs[v].append(x)
    return nbrs

def rej(g, dirs):
    tp = min((ccw(g, b) if ccw(g, b) > 1e-9 else 0.0) for b in dirs)
    tm = min((ccw(b, g) if ccw(b, g) > 1e-9 else 0.0) for b in dirs)
    return tp > 270.0 or tm > 270.0

def analyse(O, pts, maxg=2):
    """pts: cluster points (the first is the heaviest). Returns (cost, design, #forests)."""
    order = [f"v{i}" for i in range(len(pts))]
    pos = dict(CORN)
    for name, q in zip(order, pts):
        pos[name] = (O[0] + EPS*q[0], O[1] + EPS*q[1])
    nbrs = stacked(pos, order)
    if nbrs is None:
        return None
    rank = {v: len(order) - i for i, v in enumerate(order)}
    g = Game(pos, nbrs, lambda v, u: rank[u])
    F = g.forests
    n = len(F)
    if n == 0:
        return (0, {}, 0)
    full = (1 << n) - 1
    options = {}
    for v in order:
        cand = []
        for T in nbrs[v]:
            d = g.d(v, T)
            cand += [(d, T), ((d + 20) % 360, None), ((d - 20) % 360, None)]
        cand += [(float(a), None) for a in range(0, 360, 30)]
        cuts = [[a for (a, _, _) in g.cuts(par, v)] for par in F]
        single = {}
        for (gd, T) in cand:
            m = 0
            for i, par in enumerate(F):
                if T is not None and par[v] == T:
                    continue
                if rej(gd, cuts[i]):
                    m |= 1 << i
            single[(gd, T)] = m
        opts = [((), 0, 0)] + [((c,), m, 8) for c, m in single.items() if m]
        if maxg >= 2:
            for c1, m1 in single.items():
                for c2 in cand:
                    if c2 == c1:
                        continue
                    m = m1
                    for i, par in enumerate(F):
                        if m >> i & 1:
                            continue
                        if c2[1] is not None and par[v] == c2[1]:
                            continue
                        extra = [] if (c1[1] is not None and par[v] == c1[1]) else [c1[0]]
                        if rej(c2[0], cuts[i] + extra):
                            m |= 1 << i
                    if m != m1:
                        opts.append(((c1, c2), m, 15))
        # keep only maximal masks per cost
        best = {}
        for o in opts:
            key = (o[1], o[2])
            best.setdefault(key, o)
        opts = list(best.values())
        opts = [o for o in opts if not any(p is not o and (p[1] | o[1]) == p[1] and p[2] <= o[2] and (p[1], p[2]) != (o[1], o[2]) for p in opts)]
        options[v] = sorted(opts, key=lambda o: o[2])
    bestc = [None]
    def rec(i, mask, cost, pick):
        if bestc[0] is not None and cost >= bestc[0][0]:
            return
        if i == len(order):
            if mask == full:
                bestc[0] = (cost, list(pick))
            return
        # bound: remaining vertices cannot cover
        rest = 0
        for v in order[i:]:
            for o in options[v]:
                rest |= o[1]
        if (mask | rest) != full:
            return
        v = order[i]
        for gl, m, c in options[v]:
            pick.append((v, gl))
            rec(i + 1, mask | m, cost + c, pick)
            pick.pop()
    rec(0, 0, 0, [])
    if bestc[0] is None:
        return (None, None, n)
    return (bestc[0][0] + len(order), [(v, gl) for v, gl in bestc[0][1] if gl], n)

def job(args):
    O, pts = args
    try:
        r = analyse(O, pts)
    except Exception as e:
        return None
    return (O, pts, r)

if __name__ == "__main__":
    k = int(sys.argv[1]); samples = int(sys.argv[2]); seed = int(sys.argv[3])
    rng = random.Random(seed)
    Os = [(0.2196, 0.4413), (1/3, 1/3), (0.25, 0.25), (0.45, 0.45), (0.15, 0.6), (0.6, 0.15), (0.3, 0.1), (0.1, 0.3)]
    jobs = []
    for _ in range(samples):
        O = rng.choice(Os)
        pts = [(0.0, 0.0)]
        for _ in range(k - 1):
            if rng.random() < 0.6:
                b = rng.choice(pts)
                sc = rng.choice([1.0, 0.1, 0.01, 0.001])
                pts.append((b[0] + sc * rng.randint(-8, 8), b[1] + sc * rng.randint(-8, 8)))
            else:
                pts.append((float(rng.randint(-8, 8)), float(rng.randint(-8, 8))))
        if len(set(pts)) < k:
            continue
        jobs.append((O, pts))
    best = []
    with Pool(9) as pool:
        for res in pool.imap_unordered(job, jobs, chunksize=8):
            if res is None or res[2] is None or res[2][0] is None:
                continue
            O, pts, (cost, design, nf) = res
            best.append((cost, nf, O, pts, design))
    best.sort(key=lambda b: (b[0], -b[1]))
    print(len(jobs), "configs;", len(best), "solvable in the model")
    for b in best[:40]:
        print(json.dumps({"interior": b[0], "forests": b[1], "O": b[2], "pts": b[3], "design": [(v, [(round(d,1), T) for d, T in gl]) for v, gl in b[4]]}))
