"""Print the description of a parts cap (docs/coordinates.md) from a file of exponents."""
import json, sys
p = json.load(open(sys.argv[1])); p = p.get("p", p)
e = lambda k: f"2^-{k}"
g = lambda k, d: {0: "height 1"}.get(k, f"1/{2**k}" if k else "1")
print("| vertex | place | ρ |\n|---|---|---|")
print("| r | (7/32, 7/16) | height 1 |")
print(f"| upper_s | r + {e(p['us'])} (U − r) + {e(p['us'] + p['us_x'])} (X − r) | 1/{2**p.get('g_us', 4)} |")
print(f"| upper_F_s | upper_s + {e(p['uF'])} (X − upper_s) + {e(p['uF'] + p['uF_u'])} (U − upper_s) | 1/{2**p.get('g_uF', 1)} |")
print(f"| upper_F_v | upper_F_s + {e(p['uFv'])} (X − upper_F_s) + {e(p['uFv'])} (U − upper_F_s) | 1/2 |")
print("| V | r + (1/16, 1/32) = (9/32, 15/32) | 1/4 |")
print(f"| lower_s | r + {e(p['ls'])} (V − r) + {e(p['ls'] + p['ls_y'])} (Y − r) | 1/{2**p.get('g_ls', 1)} |")
print(f"| lower_F_s | lower_s + {e(p['lF'])} (Y − lower_s) + {e(p['lF'] + p['lF_v'])} (V − lower_s) | 1/{2**p.get('g_lF', 1)} |")
print(f"| lower_F_v | lower_F_s + {e(p['lFv'])} (Y − lower_F_s) + {e(p['lFv'])} (V − lower_F_s) | 1/2 |")
print()
print("| detector | v | T | S | numbers |\n|---|---|---|---|---|")
for name, v, T, w, k in (("upper_G", "upper_s", "U", "r", "uG"), ("outer", "V", "Y", "U", "ou"), ("lower_H", "r", "Y", "lower_s", "lH"), ("lower_G", "lower_s", "V", "r", "lG")):
    a = p[k + "_a"]
    gam = f"1 − {e(a)} − {e(p[k + '_g'])}" if k == "lH" else e(a + p[k + "_g"])
    print(f"| {name} | {v} | {T} | made here (w = {w}) | α = {e(a)}, γ = {gam}, η = {e(a + p[k + '_e'])}, f = {e(a + p[k + '_f'])} |")
for name, v, T, S, rk, fk in (("upper_F (on the side of X)", "upper_F_s", "X", "upper_F_v", "uR", "uFf"), ("upper_F (on the side of U)", "upper_F_s", "U", "upper_F_v", "uR", "uFf"),
                               ("lower_F (on the side of Y)", "lower_F_s", "Y", "lower_F_v", "lR", "lFf"), ("lower_F (on the side of V)", "lower_F_s", "V", "lower_F_v", "lR", "lFf")):
    print(f"| {name} | {v} | {T} | {S} | ρ = {e(p[rk])}, f = {e(p[fk])} |")
print(f"\nPockets: β is the smaller of half of the width and f / {2**p['bf']}; δ = β / {2**p['dj']}.")
