"""Frame game: can detectors on a single vertex kill every forest? (docs/small.md 9)

Usage:  PYTHONPATH=python python3 tools/small/hub_only.py [--trials 400] [--seed 1]

The hub r alone, with one to four detectors on it. Each detector gets its own sealing vertex, put
at a random place next to r (any of the three faces at r), and the detectors are taken in a random
order of weight. Prints the smallest number of forests left alive over the trials, per number of
detectors. This is the model of durer.frame, not real caps.
"""
import argparse, math, random
from fractions import Fraction as Fr
from durer import frame, gadget

ap = argparse.ArgumentParser()
ap.add_argument("--trials", type=int, default=400)
ap.add_argument("--seed", type=int, default=1)
args = ap.parse_args()
rng = random.Random(args.seed)
R = (Fr(7, 32), Fr(7, 16))
best = {}
for it in range(args.trials):
    k = rng.randint(1, 4)
    B = gadget.Builder()
    B.add("r", R, t=Fr(1))
    dets = []
    ok = True
    for i in range(k):
        a = rng.uniform(0, 2 * math.pi)
        d = 2.0 ** (-rng.uniform(6, 14))
        p = (R[0] + Fr(d * math.cos(a)).limit_denominator(1 << 40), R[1] + Fr(d * math.sin(a)).limit_denominator(1 << 40))
        try:
            f = B.locate(p)
            if B.index("r") not in f:
                ok = False
                break
            B.add(f"S{i}", p, gap=rng.randint(1, 6))
        except ValueError:
            ok = False
            break
        far = [B.names[v] for v in f if B.names[v] != "r"]
        dets.append((f"D{i}", "r", f"S{i}", f"S{i}", rng.choice(far)))
    if not ok:
        continue
    rng.shuffle(dets)
    fr = frame.Frame(B)
    n = len(fr.alive(dets))
    if k not in best or n < best[k][0]:
        best[k] = (n, len(fr.forests))
    best.setdefault(("trials", k), 0)
    best[("trials", k)] += 1
for k in (1, 2, 3, 4):
    if k in best:
        print(f"{k} detectors on r: {best[('trials', k)]} trials, fewest forests left alive {best[k][0]} (of {best[k][1]} without a first-order overlap)")
