import json, sys
from multiprocessing import Pool
from durer import recipe
GROUPS = {"outer(12)": [12], "lower_H(15)": [15], "lower_G(17)": [17], "lower_F(19)": [19], "upper_F(7)": [7],
          "upper_G(5)": [5], "upper_all(4)": [4], "lower_all(14)": [14], "V_all(11)": [11],
          "outer+lower_H": [12, 15], "upper_G+lower_G": [5, 17], "upper_F+lower_F": [7, 19],
          "H+G lower": [15, 17], "upper_G+lower_H+lower_G+outer": [5, 15, 17, 12]}
def job(item):
    name, rm = item
    rows = recipe.template_recipe()
    rows2, keep = recipe.drop(rows, rm)
    res = recipe.decide(rows2, f"build/recipe/group_{rm[0]}_{len(rm)}_{sum(rm)}", seed=3)
    return name, len(keep), res
if __name__ == "__main__":
    with Pool(4) as p:
        for name, n, res in p.imap_unordered(job, list(GROUPS.items())):
            ok = res.get("remaining") == "0" and res.get("nonoverlapping_found") == 0
            print(f"{name:32s} vertices={n:3d} all_overlap={ok}  {json.dumps(res)[:230]}", flush=True)
