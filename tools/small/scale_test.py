"""Scale every exponent of the short description by a factor and test the cap."""
import json, sys, math
from fractions import Fraction as Fr
from multiprocessing import Pool
from durer import gadget
from durer.gadget import two

def sc(k, lam, lo=3):
    return max(lo, math.ceil(k * lam))

def build(lam, dj=20, bf=16, gap=1):
    frame = []
    for name, base, spec, g in gadget.CLEAN_FRAME:
        if isinstance(spec, list):
            spec = [(sc(k, lam), c) for k, c in spec]
        frame.append((name, base, spec, g))
    b = gadget.clean_builder(frame=frame)
    for name, v, T, w, alpha, gamma, eta, f in gadget.G_TYPE:
        ea, ee, ef = (sc(-math.log2(x), lam) for x in (alpha, eta, f))
        if name == "lower_H":
            gm = 1 - two(-ea) - two(-sc(53, lam))
        else:
            gm = two(-sc(-math.log2(gamma), lam))
        S = b.sealing(name + "_s", v, T, w, two(-ea), gm, gap=gap)
        b.detector(name, v, T, S, two(-ef), eta=two(-ee), gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
    for name, v, S, T, rho, f in gadget.F_TYPE:
        b.detector(name, v, T, S, two(-sc(20, lam)), rho=two(-sc(10, lam)), gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
    return b

def job(lam):
    try:
        b = build(lam)
        res = b.decide(f"build/gadget/scale_{lam}")
    except Exception as e:
        return lam, {"error": repr(e)[:300]}
    return lam, res

if __name__ == "__main__":
    lams = [float(x) for x in sys.argv[1:]]
    with Pool(5) as p:
        for lam, res in p.imap_unordered(job, lams):
            ok = res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0
            print(f"lambda={lam} all_overlap={ok} {json.dumps(res)[:200]}", flush=True)
