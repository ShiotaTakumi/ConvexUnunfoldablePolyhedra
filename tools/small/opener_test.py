"""Does a vertex leave through the sealing vertex of its detector? (a real small cap, exact)

Usage:  PYTHONPATH=python python3 tools/small/opener_test.py      (about 2 minutes)

The hub r alone, with one detector (sealing vertex D_s next to the edge r-T, anchor behind it, two
pockets). Every rooted forest without a first-order overlap is listed (durer.fo, exact) and the
parents of r and of D_s are printed. Seen on 2026-11-29: r never hangs from D_s itself; it leaves
through the anchor or a pocket vertex of the detector, and the exits toward rim vertices less than
90 degrees from the detector do not occur.
"""
import sys, math, time
sys.path.insert(0, 'tools/small')
from fractions import Fraction as Fr
from durer import gadget
from durer.gadget import two
import lab
X, U, Y = (Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(0), Fr(1))
def deg(p, q): return math.degrees(math.atan2(float(q[1]-p[1]), float(q[0]-p[0]))) % 360
# r alone, a G-type detector toward S (near the edge r-T, a little toward w)
for T, w in (("U", "Y"), ("Y", "X"), ("X", "U"), ("U", "X")):
    B = gadget.Builder()
    B.add("r", (Fr(7, 32), Fr(7, 16)), t=Fr(1))
    S = B.sealing("D_s", "r", T, w, two(-9), two(-20), gap=1)
    B.detector("D", "r", T, S, two(-20), eta=two(-9), gap_y=1, gaps_a=(1,)*3, gaps_b=(1,)*3)
    t0 = time.time()
    count, stopped, pat, cap = lab.project(B, ["r", "D_s"])
    P = {n: B.P[i] for i, n in enumerate(B.names)}
    print(f"T={T} w={w}: g={deg(P['r'], P['D_s']):.2f}  X:{deg(P['r'], X):.2f} U:{deg(P['r'], U):.2f} Y:{deg(P['r'], Y):.2f}  "
          f"forests {cap.forest_count()}, nonoverlapping {count} ({time.time()-t0:.1f}s)")
    for k, c in sorted(pat.items(), key=lambda kv: -kv[1]):
        print("     ", c, "r->%s  D_s->%s" % k)
