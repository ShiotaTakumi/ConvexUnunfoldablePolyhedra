"""Second pass of tools/small/descend.py: moves that change several numbers together (a vertex
further from r and lighter, the detector of r following lower_s, ...).

Usage:  PYTHONPATH=python python3 tools/small/descend2.py [--workers 8]
State:  build/gadget/descend2.json (starts from build/gadget/descend.json)
"""
import argparse, json, os, sys
from multiprocessing import Pool
sys.path.insert(0, "tools/small")
import descend

MOVES = {
    "us-4,g+2": {"us": -4, "g_us": 2}, "us-2,g+1": {"us": -2, "g_us": 1}, "us-1": {"us": -1},
    "ls-4,g+2,lH-4": {"ls": -4, "g_ls": 2, "lH_a": -4}, "ls-2,g+1,lH-2": {"ls": -2, "g_ls": 1, "lH_a": -2},
    "ls-1,lH-1": {"ls": -1, "lH_a": -1}, "ls-2,lH-2": {"ls": -2, "lH_a": -2}, "ls-1": {"ls": -1},
    "lH-2": {"lH_a": -2}, "lH-1": {"lH_a": -1}, "ls-2,g+1": {"ls": -2, "g_ls": 1},
    "us-2,ls-2,lH-2,g+1": {"us": -2, "ls": -2, "lH_a": -2, "g_us": 1, "g_ls": 1},
    "us-1,ls-1,lH-1": {"us": -1, "ls": -1, "lH_a": -1},
    "lFv-2": {"lFv": -2}, "uF-1": {"uF": -1}, "lF-1": {"lF": -1}, "lR-1": {"lR": -1}, "ou_g-1": {"ou_g": -1},
    "lH_g-1": {"lH_g": -1}, "us_x-1": {"us_x": -1}, "ls_y-2": {"ls_y": -2}, "uF_u-1": {"uF_u": -1},
    "g_us+2": {"g_us": 2}, "g_ls+2": {"g_ls": 2},
}
DEFAULT = {"g_us": 4, "g_ls": 1}


def apply(p, mv):
    q = dict(p)
    for k, d in MOVES[mv].items():
        q[k] = q.get(k, DEFAULT.get(k, 0)) + d
    ok = all(v >= 1 for k, v in q.items() if not k.endswith("_e") and k != "lF_v") and q.get("g_us", 4) <= 40 and q.get("g_ls", 1) <= 40
    return q if ok else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--state", default="build/gadget/descend2.json")
    ap.add_argument("--rounds", type=int, default=40)
    args = ap.parse_args()
    if os.path.exists(args.state):
        st = json.load(open(args.state))
    else:
        st = {"p": json.load(open("build/gadget/descend.json"))["p"], "fails": {}, "log": []}
    p, fails = st["p"], st["fails"]
    with Pool(args.workers) as pool:
        for rnd in range(1, args.rounds + 1):
            order = sorted(MOVES, key=lambda m: (fails.get(m, 0), list(MOVES).index(m)))
            cands = [(m, apply(p, m)) for m in order]
            cands = [(m, q) for m, q in cands if q is not None][:args.workers]
            results = pool.map(descend.test, [(f"d2_r{rnd}_{i}", q) for i, (m, q) in enumerate(cands)])
            passed = [m for (m, q), (tag, ok, msg) in zip(cands, results) if ok]
            for (m, q), (tag, ok, msg) in zip(cands, results):
                fails[m] = 0 if ok else fails.get(m, 0) + 1
            accepted = []
            if passed:
                q = dict(p)
                keys = set()
                for m in passed:            # moves on disjoint numbers, largest first
                    if keys & set(MOVES[m]):
                        continue
                    q2 = apply(q, m)
                    if q2 is not None:
                        q, keys = q2, keys | set(MOVES[m])
                        accepted.append(m)
                if len(accepted) > 1:
                    tag, ok, msg = descend.test((f"d2_r{rnd}_all", q))
                    if not ok:
                        accepted = accepted[:1]
                        q = apply(p, accepted[0])
                p = q
                for m in MOVES:               # the state changed: give every move another chance
                    fails[m] = min(fails.get(m, 0), 1)
            st["p"] = p
            st["log"].append({"round": rnd, "tried": [m for m, _ in cands], "passed": passed, "accepted": accepted})
            json.dump(st, open(args.state, "w"), indent=1)
            print(f"round {rnd}: passed {passed} accepted {accepted}  us={p['us']} ls={p['ls']} lH_a={p['lH_a']} g_us={p.get('g_us', 4)} g_ls={p.get('g_ls', 1)}", flush=True)
            if not passed and all(fails.get(m, 0) >= 2 for m in MOVES if apply(p, m) is not None):
                break


if __name__ == "__main__":
    main()
