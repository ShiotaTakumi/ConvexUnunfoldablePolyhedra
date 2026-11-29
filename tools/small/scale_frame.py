"""Scale only the exponents of the frame (the detectors keep their own scales)."""
import json, sys, math
from multiprocessing import Pool
from durer import gadget
def job(lam):
    frame = []
    for name, base, spec, g in gadget.CLEAN_FRAME:
        if isinstance(spec, list):
            spec = [(max(3, math.ceil(k * lam)), c) for k, c in spec]
        frame.append((name, base, spec, g))
    try:
        b = gadget.add_detectors(gadget.clean_builder(frame=frame), gap=1)
        res = b.decide(f"build/gadget/scaleframe_{lam}")
    except Exception as e:
        return lam, {"error": repr(e)[:300]}
    return lam, res
if __name__ == "__main__":
    with Pool(3) as p:
        for lam, res in p.imap_unordered(job, [float(x) for x in sys.argv[1:]]):
            ok = res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0
            print(f"frame lambda={lam} all_overlap={ok} {json.dumps(res)[:200]}", flush=True)
