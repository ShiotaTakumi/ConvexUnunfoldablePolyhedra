import json, collections, os, sys
from durer import recipe
rows = recipe.template_recipe()
names_full = ["X","U","Y"] + [r["name"] for r in rows]
base = list(range(3,23))
for m in [25,28,31,34,37,40,43,46,49,52,55,58,61,64,67,70]:
    f = f"build/recipe/drop{m}/nonoverlapping.jsonl"
    if not os.path.exists(f"build/recipe/drop{m}/summary.json"): continue
    forests = [json.loads(l)["parent"] for l in open(f) if l.strip()]
    if not forests: print(m, "no forest"); continue
    rows2, keep = recipe.drop(rows, [m])
    idx = {v:i for i,v in enumerate(keep)}
    inv = []
    # pocket vertices j,k and the base rows: parents that are the same in all forests found
    for v in base + [m-2, m-1]:
        ps = {keep[par[idx[v]]] for par in forests}
        if len(ps) == 1:
            inv.append(f"{names_full[v]}->{names_full[ps.pop()]}")
        else:
            inv.append(f"{names_full[v]}->{{{','.join(sorted(names_full[p] for p in ps))}}}")
    print(f"== drop {names_full[m]} ({m}): {len(forests)} forests")
    print("   " + "; ".join(inv))
