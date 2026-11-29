"""Try designs built from the parts of durer.gadget (frame vertices, sealing vertices, detectors)."""
import json, sys
from fractions import Fraction as Fr
from durer import gadget
from durer.gadget import two

def build(frame, gtypes=(), ftypes=(), seals=(), gap=1):
    b = gadget.clean_builder(frame=frame)
    for name, v, T, w, alpha, gamma in seals:
        b.sealing(name, v, T, w, alpha, gamma, gap=gap)
    for name, v, T, w, alpha, gamma, eta, f in gtypes:
        S = b.sealing(name + "_s", v, T, w, alpha, gamma, gap=gap)
        b.detector(name, v, T, S, f, eta=eta, gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
    for name, v, S, T, rho, f in ftypes:
        b.detector(name, v, T, S, f, rho=rho, gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
    return b

def report(b, work, focus):
    res = b.decide(work)
    ok = res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0
    print(f"vertices={len(b.P)} interior={len(b.P)-3} all_overlap={ok} {json.dumps(res)[:170]}", flush=True)
    if res.get("nonoverlapping_found"):
        for line in open(f"{work}/nonoverlapping.jsonl"):
            par = json.loads(line)["parent"]
            print("   " + "; ".join(f"{b.names[v]}->{b.names[par[v]]}" for v in range(3, len(par)) if any(b.names[v] == x or b.names[v].endswith(x) for x in focus)))
    return ok

F = {f[0]: f for f in gadget.CLEAN_FRAME}
G = {g[0]: g for g in gadget.G_TYPE}

if __name__ == "__main__":
    which = sys.argv[1]
    if which == "reduced50":
        frame = [F["r"], F["upper_s"], F["V"], F["lower_s"]]
        seals = [("upper_v", "upper_s", "X", "U", two(-18), two(-18)), ("lower_v", "lower_s", "Y", "V", two(-17), two(-17))]
        ftypes = [("upper_1", "upper_s", "upper_v", "X", two(-10), two(-20)), ("upper_0", "upper_s", "upper_v", "U", two(-10), two(-20)),
                  ("lower_1", "lower_s", "lower_v", "Y", two(-10), two(-20)), ("lower_0", "lower_s", "lower_v", "V", two(-10), two(-20))]
        b = build(frame, gtypes=[G["outer"], G["lower_H"]], ftypes=ftypes, seals=seals)
        report(b, "build/gadget/d_reduced50", ["r", "V", "upper_s", "lower_s", "_s", "_y", "_v"])

    if which.startswith("direct"):
        # u and l next to r, close to the directions of X and Y; detectors on their two exits
        ku, kl = (int(x) for x in (sys.argv[2:4] or (8, 8)))
        gu, gl = (int(x) for x in (sys.argv[4:6] or (1, 1)))
        frame = [F["r"], F["V"],
                 ("u", "r", [(ku, "X"), (ku + 4, "U")], gu),
                 ("l", "r", [(kl, "Y"), (kl + 1, "V")], gl)]
        seals = [("u_v", "u", "X", "U", two(-18), two(-18)), ("l_v", "l", "Y", "V", two(-17), two(-17))]
        ftypes = [("u_1", "u", "u_v", "X", two(-10), two(-20)), ("u_0", "u", "u_v", "U", two(-10), two(-20)),
                  ("l_1", "l", "l_v", "Y", two(-10), two(-20)), ("l_0", "l", "l_v", "V", two(-10), two(-20))]
        gt = [G["outer"], ("lower_H", "r", "Y", "l", two(-25), 1 - two(-25) - two(-53), two(-25), two(-27))]
        if which == "direct_noH":
            gt = gt[:1]
        b = build(frame, gtypes=gt, ftypes=ftypes, seals=seals)
        from durer import recipe
        import math
        cap = recipe.to_cap(b.rows); cm = max(cap.c)
        lg = lambda x: math.log2(x.numerator) - math.log2(x.denominator)
        print("log2 c:", {b.names[i]: round(lg(Fr(cap.c[i], cm)), 1) for i in range(3, 7)})
        report(b, f"build/gadget/d_{which}_{ku}_{kl}_{gu}_{gl}", ["r", "V", "u", "l", "_s", "_y", "_v"])

    if which == "noFv":
        # the anchors of the F vertices use the other exit as their second apex: no F_v
        frame = [f for f in gadget.CLEAN_FRAME if not f[0].endswith("F_v")]
        b = gadget.clean_builder(frame=frame)
        gap = 1
        for name, v, T, w, alpha, gamma, eta, f in gadget.G_TYPE:
            S = b.sealing(name + "_s", v, T, w, alpha, gamma, gap=gap)
            b.detector(name, v, T, S, f, eta=eta, gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
        at, as_ = (two(-int(x)) for x in (sys.argv[2:4] or (20, 27)))
        for name, v, T, S in [("upper_F_1", "upper_F_s", "X", "U"), ("upper_F_0", "upper_F_s", "U", "X"),
                              ("lower_F_1", "lower_F_s", "Y", "V"), ("lower_F_0", "lower_F_s", "V", "Y")]:
            b.detector(name, v, T, S, two(-20), at=at, as_=as_, gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
        report(b, "build/gadget/d_noFv", ["r", "V", "_s", "_y", "_v"])

    if which == "noGs":
        # the detectors of upper_s and lower_s use the satellite (upper_F_s, lower_F_s) as their
        # second apex instead of a sealing vertex of their own
        b = gadget.clean_builder()
        gap = 1
        at, as_ = (two(-int(x)) for x in (sys.argv[2:4] or (31, 40)))
        fexp = int(sys.argv[4]) if len(sys.argv) > 4 else 34
        for name, v, T, w, alpha, gamma, eta, f in gadget.G_TYPE:
            if name in ("upper_G", "lower_G"):
                S = "upper_F_s" if name == "upper_G" else "lower_F_s"
                b.detector(name, v, T, S, two(-fexp), at=at, as_=as_, gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
            else:
                S = b.sealing(name + "_s", v, T, w, alpha, gamma, gap=gap)
                b.detector(name, v, T, S, f, eta=eta, gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
        for name, v, S, T, rho, f in gadget.F_TYPE:
            b.detector(name, v, T, S, f, rho=rho, gap_y=gap, gaps_a=(gap,)*3, gaps_b=(gap,)*3)
        report(b, f"build/gadget/d_noGs_{sys.argv[2] if len(sys.argv)>2 else 31}", ["r", "V", "_s", "_y", "_v", "upper_G", "lower_G"])
