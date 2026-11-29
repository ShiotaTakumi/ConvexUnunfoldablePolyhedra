import json, sys
from fractions import Fraction as Fr
from multiprocessing import Pool
from durer import gadget
BASE = {f[0]: f for f in gadget.CLEAN_FRAME}
NAMES = [f[0] for f in gadget.CLEAN_FRAME]
VARIANTS = {
  "V_1/16_1/32_t4": ("V", "r", (Fr(1,16), Fr(1,32)), -4),
  "V_1/16_1/32_t5": ("V", "r", (Fr(1,16), Fr(1,32)), -5),
  "V_1/16_15/512_t4": ("V", "r", (Fr(1,16), Fr(15,512)), -4),
  "uF_8_13_t20": ("upper_F_s", "upper_s", [(8,"X"),(13,"U")], -20),
  "uF_8_13+15_t21": ("upper_F_s", "upper_s", [(8,"X"),(13,"U"),(15,"U")], -21),
  "uF_8_13+15_t20": ("upper_F_s", "upper_s", [(8,"X"),(13,"U"),(15,"U")], -20),
  "uF_8_12_t20": ("upper_F_s", "upper_s", [(8,"X"),(12,"U")], -20),
  "lF_8_9_t22": ("lower_F_s", "lower_s", [(8,"Y"),(9,"V")], -22),
  "lF_8_9+11_t22": ("lower_F_s", "lower_s", [(8,"Y"),(9,"V"),(11,"V")], -22),
  "lF_8_9_t21": ("lower_F_s", "lower_s", [(8,"Y"),(9,"V")], -21),
}
def job(item):
    tag, spec = item
    frame = [spec if f[0] == spec[0] else f for f in gadget.CLEAN_FRAME]
    try:
        b = gadget.add_detectors(gadget.clean_builder(frame=frame, original=tuple(x for x in NAMES if x != spec[0])))
        res = b.decide(f"build/gadget/v_{tag.replace('/','_')}")
    except Exception as e:
        return tag, {"error": repr(e)[:200]}
    return tag, res
if __name__ == "__main__":
    sel = sys.argv[1:] or list(VARIANTS)
    with Pool(5) as p:
        for tag, res in p.imap_unordered(job, [(k, VARIANTS[k]) for k in sel]):
            ok = res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0
            print(f"{tag:22s} all_overlap={ok}  {json.dumps(res)[:150]}", flush=True)
