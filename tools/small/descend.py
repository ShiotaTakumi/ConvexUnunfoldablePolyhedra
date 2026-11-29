"""Make the scales of the parts cap coarser, one exponent at a time, keeping the property.

Usage:  PYTHONPATH=python python3 tools/small/descend.py [--workers 8] [--state build/gadget/descend.json]

Every exponent k below stands for a factor 2^-k in the description of docs/coordinates.md section 6.
A step lowers one exponent; it is kept if the cap can still be built (strictly convex, every part
in its face) and fo_zdd finds no nonoverlapping forest (first-order model). The state is saved
after every accepted step. This is a search, not a proof: the final cap has to be certified.
"""
import argparse, json, os, sys
from multiprocessing import Pool
from durer import gadget
from durer.gadget import two

START = {
    "us": 24, "us_x": 4, "ls": 20, "ls_y": 8, "uF": 8, "uF_u": 5, "lF": 8, "lF_v": 1, "uFv": 18, "lFv": 17,
    "uG_a": 31, "uG_e": 1, "uG_f": 3, "uG_g": 9,
    "ou_a": 9, "ou_e": 0, "ou_f": 11, "ou_g": 11,
    "lH_a": 25, "lH_e": 0, "lH_f": 2, "lH_g": 53,
    "lG_a": 30, "lG_e": 1, "lG_f": 3, "lG_g": 12,
    "uR": 10, "uFf": 20, "lR": 10, "lFf": 20, "bf": 16, "dj": 20,
}
MOVABLE = ["us", "ls", "uFv", "lFv", "uG_a", "uG_f", "uG_g", "ou_a", "ou_f", "ou_g", "lH_a", "lH_f", "lH_g",
           "lG_a", "lG_f", "lG_g", "uR", "uFf", "lR", "lFf", "bf", "dj", "uF", "lF"]
FLOOR = {"bf": 2, "dj": 2}


def build(p):
    F = {f[0]: f for f in gadget.CLEAN_FRAME}
    frame = [F["r"],
             ("upper_s", "r", [(p["us"], "U"), (p["us"] + p["us_x"], "X")], p.get("g_us", 4)),
             ("upper_F_s", "upper_s", [(p["uF"], "X"), (p["uF"] + p["uF_u"], "U")], p.get("g_uF", 1)),
             ("upper_F_v", "upper_F_s", [(p["uFv"], "X"), (p["uFv"], "U")], 1),
             F["V"],
             ("lower_s", "r", [(p["ls"], "V"), (p["ls"] + p["ls_y"], "Y")], p.get("g_ls", 1)),
             ("lower_F_s", "lower_s", [(p["lF"], "Y"), (p["lF"] + p["lF_v"], "V")], p.get("g_lF", 1)),
             ("lower_F_v", "lower_F_s", [(p["lFv"], "Y"), (p["lFv"], "V")], 1)]
    b = gadget.clean_builder(frame=frame)
    kw = dict(gap_y=1, gaps_a=(1, 1, 1), gaps_b=(1, 1, 1), bf=p["bf"], dj=p["dj"])
    for name, v, T, w, key in (("upper_G", "upper_s", "U", "r", "uG"), ("outer", "V", "Y", "U", "ou"),
                               ("lower_H", "r", "Y", "lower_s", "lH"), ("lower_G", "lower_s", "V", "r", "lG")):
        a = p[key + "_a"]
        gamma = 1 - two(-a) - two(-p[key + "_g"]) if key == "lH" else two(-(a + p[key + "_g"]))
        S = b.sealing(name + "_s", v, T, w, two(-a), gamma, gap=1)
        b.detector(name, v, T, S, two(-(a + p[key + "_f"])), eta=two(-(a + p[key + "_e"])), **kw)
    for name, v, S, T, rk, fk in (("upper_F_1", "upper_F_s", "upper_F_v", "X", "uR", "uFf"),
                                  ("upper_F_0", "upper_F_s", "upper_F_v", "U", "uR", "uFf"),
                                  ("lower_F_1", "lower_F_s", "lower_F_v", "Y", "lR", "lFf"),
                                  ("lower_F_0", "lower_F_s", "lower_F_v", "V", "lR", "lFf")):
        b.detector(name, v, T, S, two(-p[fk]), rho=two(-p[rk]), **kw)
    return b


def test(args):
    tag, p = args
    try:
        b = build(p)
        res = b.decide(f"build/gadget/descend/{tag}", timeout=900)
    except Exception as e:
        return tag, False, repr(e)[:120]
    ok = res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0
    return tag, ok, json.dumps(res)[:120]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--state", default="build/gadget/descend.json")
    args = ap.parse_args()
    if os.path.exists(args.state):
        st = json.load(open(args.state))
    else:
        st = {"p": dict(START), "step": {k: 8 for k in MOVABLE}, "log": []}
    p, step = st["p"], st["step"]
    with Pool(args.workers) as pool:
        tag, ok, msg = test(("start", p))
        print("start", ok, msg, flush=True)
        if not ok:
            return
        rnd = 0
        while any(s >= 1 for s in step.values()):
            rnd += 1
            cands = []
            for k in sorted(MOVABLE, key=lambda k: -p[k]):
                s = step[k]
                while s >= 1 and p[k] - s < FLOOR.get(k, 1):
                    s //= 2
                step[k] = s
                if s >= 1:
                    q = dict(p)
                    q[k] -= s
                    cands.append((k, q))
            if not cands:
                break
            cands = cands[:args.workers]
            results = pool.map(test, [(f"r{rnd}_{k}", q) for k, q in cands])
            passed = [k for (k, q), (tag, ok, msg) in zip(cands, results) if ok]
            for (k, q), (tag, ok, msg) in zip(cands, results):
                if not ok:
                    step[k] //= 2
            if len(passed) > 1:      # do they hold together?
                q = dict(p)
                for k in passed:
                    q[k] -= step[k]
                tag, ok, msg = test((f"r{rnd}_all", q))
                if not ok:
                    passed = passed[:1]
            for k in passed:
                p[k] -= step[k]
            st["log"].append({"round": rnd, "tried": [k for k, _ in cands], "accepted": passed})
            json.dump(st, open(args.state, "w"), indent=1)
            print(f"round {rnd}: tried {[k for k, _ in cands]} accepted {passed}  sum={sum(p[k] for k in MOVABLE)}  p={p}", flush=True)


if __name__ == "__main__":
    main()
