"""Frame game on the template's frame: which forests does each detector alone kill?"""
import json, collections, sys
from durer import frame
p = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "output/small/shallow/exponents.json"))
fr = frame.Frame(frame.frame_from_exponents(p))
D = frame.TEMPLATE_DETECTORS
print(f"{fr.n - 3} interior vertices, {len(fr.forests)} forests without a first-order overlap, alive with all detectors: {len(fr.alive(D))}")
main = ["r", "V", "upper_s", "upper_F_s", "lower_s", "lower_F_s"]
out = {}
for skip in [d[0] for d in D]:
    al = fr.alive([d for d in D if d[0] != skip])
    pat = collections.Counter(tuple(fr.names[par[fr.index(v)]] for v in main) for par in al)
    out[skip] = {"only_this_detector_kills": len(al), "patterns": [{"count": c, **dict(zip(main, k))} for k, c in pat.most_common()]}
    print(f"== only {skip} kills {len(al)} forests; parents of (r, V, upper_s, upper_F_s, lower_s, lower_F_s):")
    for k, c in pat.most_common(8):
        print(f"   {c:5d}  " + "  ".join(f"{a.replace('upper_','u').replace('lower_','l')}->{b.replace('upper_','u').replace('lower_','l')}" for a, b in zip(main, k)))
json.dump(out, open("output/small/frame_roles.json", "w"), indent=1)
