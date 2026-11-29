"""Frame game: random frames with a few detectors, each improved by fo_frame for a short time.

Usage:  PYTHONPATH=python python3 tools/small/frame_random.py --seed 1 --count 40 [--seconds 90]
Writes build/frame/random/*.frame and prints one line per structure: cost and the best number of
alive forests reached. cost = frame vertices + 8 per detector (a sealing vertex and seven more).
"""
import argparse, json, os, random, subprocess
from fractions import Fraction as Fr
from durer import frame, gadget, recipe

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--count", type=int, default=20)
ap.add_argument("--seconds", type=int, default=90)
args = ap.parse_args()
rng = random.Random(args.seed)
os.makedirs("build/frame/random", exist_ok=True)
R0 = (Fr(7, 32), Fr(7, 16))

def rand_offset(scale):
    import math
    a = rng.uniform(0, 2 * math.pi)
    l = scale * 2.0 ** (-rng.uniform(1, 6))
    return (Fr(l * math.cos(a)).limit_denominator(1 << 40), Fr(l * math.sin(a)).limit_denominator(1 << 40))

for it in range(args.count):
    k = rng.randint(3, 6)
    points = [("r", None, R0, 1)]
    scales = {"r": 0.2}
    for i in range(1, k):
        base = rng.choice([p[0] for p in points])
        sc = scales[base] * (2.0 ** (-rng.choice([0, 0, 4, 8, 16])))
        off = rand_offset(sc)
        name = f"f{i}"
        points.append((name, base, off, Fr(1, 2 ** rng.randint(1, 5))))
        scales[name] = max(abs(float(off[0])), abs(float(off[1])))
    # the triangulation of the frame alone, to choose edges for the detectors
    b = gadget.Builder()
    try:
        pos = {}
        for name, base, off, rho in points:
            p = off if base is None else (pos[base][0] + off[0], pos[base][1] + off[1])
            pos[name] = p
            f = b.locate(p)
            tm = b.tmax(f, p)
            b.add(name, p, t=(Fr(1) if tm is None else tm * rho))
    except ValueError:
        continue
    edges = []
    for f in b.faces:
        for i in range(3):
            v, T, w = f[i], f[(i + 1) % 3], f[(i + 2) % 3]
            if v >= 3:
                edges.append((b.names[v], b.names[T], b.names[w]))
                edges.append((b.names[v], b.names[w], b.names[T]))
    m = rng.randint(3, 6)
    if len(edges) < m:
        continue
    seals, dets = [], []
    for j, (v, T, w) in enumerate(rng.sample(edges, m)):
        s = f"s{j}"
        seals.append((s, v, T, w, 2.0 ** (-rng.uniform(1, 6)), 2.0 ** (-rng.uniform(2, 8)), 0.5))
        dets.append((f"d{j}", v, s, s))
    tag = f"r{args.seed}_{it}"
    path = f"build/frame/random/{tag}.frame"
    frame.write_frame_file(points, seals, dets, path)
    try:
        out = subprocess.run(["cpp/fo_search/build/fo_frame", "search", path, "--seed", str(args.seed), "--seconds", str(args.seconds),
                              "--out", "build/frame/random", "--tag", tag, "--node-limit", "20000000"],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=args.seconds + 120).stdout.strip().splitlines()
    except subprocess.TimeoutExpired:
        continue
    if not out:
        continue
    print(json.dumps({"tag": tag, "frame": k, "detectors": m, "cost": k + 8 * m, "start": out[0][:70], "end": out[-1][:50]}), flush=True)
