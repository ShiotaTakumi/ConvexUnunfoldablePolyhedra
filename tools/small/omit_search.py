"""Leave one part out of the parts cap and look for other numbers that keep the property.

Usage:  PYTHONPATH=python python3 tools/small/omit_search.py --omit lower_G --trials 60 [--workers 8]

Starts from the exponents of build/gadget/descend.json (or the defaults of descend.py), removes the
named part (a detector, or `upper_F_v`-less variants are not covered here), and tries random
changes of the exponents and of the place of V. A trial passes if the cap can be built and fo_zdd
finds no nonoverlapping forest (first-order model). Results go to build/gadget/omit_<part>.jsonl.
"""
import argparse, json, os, random, sys
from fractions import Fraction as Fr
from multiprocessing import Pool
sys.path.insert(0, "tools/small")
import descend
from durer import gadget
from durer.gadget import two

G_KEYS = {"upper_G": "uG", "outer": "ou", "lower_H": "lH", "lower_G": "lG"}


def build(p, omit):
    F = {f[0]: f for f in gadget.CLEAN_FRAME}
    V = ("V", "r", (Fr(p.get("Vx", "1/16")), Fr(p.get("Vy", "1/32"))), 2)
    frame = [F["r"],
             ("upper_s", "r", [(p["us"], "U"), (p["us"] + p["us_x"], "X")], 4),
             ("upper_F_s", "upper_s", [(p["uF"], "X"), (p["uF"] + p["uF_u"], "U")], 1),
             ("upper_F_v", "upper_F_s", [(p["uFv"], "X"), (p["uFv"], "U")], 1),
             V,
             ("lower_s", "r", [(p["ls"], "V"), (p["ls"] + p["ls_y"], "Y")], 1),
             ("lower_F_s", "lower_s", [(p["lF"], "Y"), (p["lF"] + p["lF_v"], "V")], 1),
             ("lower_F_v", "lower_F_s", [(p["lFv"], "Y"), (p["lFv"], "V")], 1)]
    b = gadget.clean_builder(frame=frame)
    kw = dict(gap_y=1, gaps_a=(1, 1, 1), gaps_b=(1, 1, 1), bf=p["bf"], dj=p["dj"])
    for name, v, T, w in (("upper_G", "upper_s", "U", "r"), ("outer", "V", "Y", "U"),
                          ("lower_H", "r", "Y", "lower_s"), ("lower_G", "lower_s", "V", "r")):
        if name in omit:
            continue
        key = G_KEYS[name]
        a = p[key + "_a"]
        gamma = 1 - two(-a) - two(-p[key + "_g"]) if key == "lH" else two(-(a + p[key + "_g"]))
        S = b.sealing(name + "_s", v, T, w, two(-a), gamma, gap=1)
        b.detector(name, v, T, S, two(-(a + p[key + "_f"])), eta=two(-(a + p[key + "_e"])), **kw)
    for name, v, S, T, rk, fk in (("upper_F_1", "upper_F_s", "upper_F_v", "X", "uR", "uFf"),
                                  ("upper_F_0", "upper_F_s", "upper_F_v", "U", "uR", "uFf"),
                                  ("lower_F_1", "lower_F_s", "lower_F_v", "Y", "lR", "lFf"),
                                  ("lower_F_0", "lower_F_s", "lower_F_v", "V", "lR", "lFf")):
        if name in omit:
            continue
        b.detector(name, v, T, S, two(-p[fk]), rho=two(-p[rk]), **kw)
    return b


def trial(args):
    tag, p, omit = args
    try:
        b = build(p, omit)
        res = b.decide(f"build/gadget/omit/{tag}", timeout=600)
    except Exception as e:
        return tag, p, False, repr(e)[:100]
    ok = res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0
    return tag, p, ok, json.dumps(res)[:100]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--omit", required=True)
    ap.add_argument("--trials", type=int, default=60)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    omit = tuple(args.omit.split(","))
    base = dict(descend.START)
    if os.path.exists("build/gadget/descend.json"):
        base = json.load(open("build/gadget/descend.json"))["p"]
    rng = random.Random(args.seed)
    Vs = [("1/16", "1/32"), ("1/16", "15/512"), ("1/16", "7/256"), ("1/16", "9/256"), ("1/8", "1/16"), ("1/32", "1/64"), ("3/64", "3/128")]
    jobs = [(f"{args.omit}_0", dict(base), omit)]
    for i in range(1, args.trials):
        p = dict(base)
        for k in rng.sample(descend.MOVABLE + ["us_x", "ls_y", "uF_u", "lF_v"], rng.randint(1, 5)):
            p[k] = max(1, p[k] + rng.choice([-3, -2, -1, 1, 2, 3, 5]))
        if rng.random() < 0.5:
            p["Vx"], p["Vy"] = rng.choice(Vs)
        jobs.append((f"{args.omit}_{i}", p, omit))
    out = open(f"build/gadget/omit_{args.omit}.jsonl", "a")
    n_ok = 0
    with Pool(args.workers) as pool:
        for tag, p, ok, msg in pool.imap_unordered(trial, jobs):
            out.write(json.dumps({"tag": tag, "ok": ok, "p": p, "msg": msg}) + "\n")
            out.flush()
            n_ok += ok
            if ok:
                print("PASS", tag, json.dumps(p), flush=True)
    print(f"omit {args.omit}: {n_ok} of {len(jobs)} trials pass", flush=True)


if __name__ == "__main__":
    main()
