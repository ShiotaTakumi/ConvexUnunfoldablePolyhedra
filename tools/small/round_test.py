"""Round the cap of tools/small/descend.py to fewer binary places and test it (first-order model)."""
import json, sys
from multiprocessing import Pool
sys.path.insert(0, "tools/small")
import descend
from durer import gadget, axis

def job(bits):
    B, HB = bits
    p = json.load(open("build/gadget/descend_snapshot.json"))["p"]
    b = descend.build(p)
    P, H, births, names = gadget.template_order(b)
    rules = axis.from_points(P, births)
    rho = axis.ratios(P, H, births)
    res = axis.decide(rules, rho, births, names, f"build/gadget/round_{B}_{HB}", xy_bits=B, h_bits=HB)
    return bits, res

if __name__ == "__main__":
    todo = [tuple(int(x) for x in a.split(",")) for a in sys.argv[1:]]
    with Pool(len(todo)) as pool:
        for bits, res in pool.imap_unordered(job, todo):
            print(bits, res.get("all_overlap"), json.dumps(res)[:160], flush=True)
