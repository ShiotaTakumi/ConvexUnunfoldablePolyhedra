import json, sys, collections
from multiprocessing import Pool
from durer import recipe
M = [25,28,31,34,37,40,43,46,49,52,55,58,61,64,67,70]
def job(m):
    rows = recipe.template_recipe()
    rows2, keep = recipe.drop(rows, [m])
    res = recipe.decide(rows2, f"build/recipe/drop{m}", all_valid=16, seed=7)
    return m, res
if __name__ == "__main__":
    with Pool(4) as p:
        for m, res in p.imap_unordered(job, M):
            print(m, json.dumps(res)[:300], flush=True)
