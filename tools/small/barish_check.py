import sys, math
sys.path.insert(0, "tools/small")
from game import Game
from durer.template import load
from durer import fo
from fractions import Fraction
t = load("lean"); cap = fo.from_template(t)
P = {v: (float(Fraction(t.rows[v][0], 2**168)), float(Fraction(t.rows[v][1], 2**168))) for v in range(t.n)}
names = {0:"X",1:"U",2:"Y",3:"r",11:"V",4:"us",7:"uF",14:"ls",19:"lF"}
S = [3, 11, 4, 7, 14, 19]
keep = set(S) | {0,1,2}
# exact differences for nested points
def vec(a, b):
    return (Fraction(t.rows[b][0]-t.rows[a][0]), Fraction(t.rows[b][1]-t.rows[a][1]))
class G2(Game):
    def d(self, v, u):
        x, y = vec(v, u); m = max(abs(x), abs(y))
        return math.degrees(math.atan2(float(y/m), float(x/m))) % 360.0
def moment(v, u):
    x, y = vec(v, u)
    d2 = x*x + y*y
    c = cap.c_exact[u]
    val = c*c*d2
    return math.log2(val.numerator) - math.log2(val.denominator)
nbrs = {v: [u for u in dict.fromkeys(cap.nbrs[v]) if u in keep] for v in S}
g = G2(P, nbrs, moment)
print("skeleton neighbours:", {names[v]: [names[u] for u in nb] for v, nb in nbrs.items()})
print("valid skeleton forests:", len(g.forests))
gad = {4: [1], 7: [0, 1], 11: [(117.0, 2)], 3: [(44.0, None)], 14: [11], 19: [2, 11]}
alive = [par for par in g.forests if not any(g.killed_by(par, v, gl) for v, gl in gad.items())]
print("alive with Barish's gadgets:", len(alive))
for par in alive[:12]:
    print("  ", {names[v]: names[p] for v, p in par.items()})

def alive(gad):
    return [par for par in g.forests if not any(g.killed_by(par, v, gl) for v, gl in gad.items())]
base = {4: [1], 7: [0, 1], 11: [(117.0, 2)], 3: [(44.0, None)], 14: [11], 19: [2, 11]}
print("Barish:", len(alive(base)))
for v in (7, 19, 4, 14, 11, 3):
    print(names[v], "exits:", {names[u]: round(g.d(v, u), 1) for u in nbrs[v]})
import itertools
# one gadget per vertex at any direction (every 5 degrees), no opener: best achievable
best = {}
for v in (7, 19):
    res = []
    for a in range(0, 360, 5):
        gad = dict(base); gad[v] = [(float(a), None)]
        res.append((len(alive(gad)), a))
    res.sort(); best[v] = res[:6]
    print("single gadget at", names[v], "best (alive, direction):", res[:6])
gad = dict(base); gad[7] = [(float(best[7][0][1]), None)]; gad[19] = [(float(best[19][0][1]), None)]
al = alive(gad)
print("both F groups replaced by one gadget each:", len(al))
for par in al[:8]: print("  ", {names[v]: names[p] for v, p in par.items()})

print("--- which gadget kills selected states")
inv = {n: v for v, n in names.items()}
def killers(state):
    par = {inv[a]: inv[b] for a, b in state.items()}
    if par not in g.forests:
        return "not a valid skeleton forest"
    return [names[v] for v, gl in base.items() if g.killed_by(par, v, gl)]
for st in [
    {"r":"X","V":"U","us":"r","uF":"us","ls":"r","lF":"ls"},
    {"r":"X","V":"U","us":"uF","uF":"X","ls":"r","lF":"ls"},
    {"r":"X","V":"U","us":"r","uF":"X","ls":"r","lF":"ls"},
    {"r":"Y","V":"U","us":"r","uF":"us","ls":"Y","lF":"ls"},
    {"r":"Y","V":"U","us":"r","uF":"us","ls":"V","lF":"Y"},
    {"r":"Y","V":"U","us":"r","uF":"us","ls":"lF","lF":"Y"},
    {"r":"U","V":"U","us":"r","uF":"us","ls":"r","lF":"ls"},
    {"r":"ls","V":"U","us":"r","uF":"us","ls":"Y","lF":"ls"},
]:
    print(st, "->", killers(st))
# reduced design in the model: no uF / lF level; F-type detectors on us (X, U) and ls (Y, V)
S2 = [3, 11, 4, 14]
nb2 = {v: [u for u in nbrs[v] if u in S2 or u < 3] for v in S2}
g2 = G2(P, nb2, moment)
print("reduced skeleton forests:", len(g2.forests))
red = {4: [0, 1], 14: [2, 11], 11: [(117.0, 2)], 3: [(44.0, None)]}
al = [par for par in g2.forests if not any(g2.killed_by(par, v, gl) for v, gl in red.items())]
print("alive in the reduced design (model):", len(al))
for par in al[:20]: print("  ", {names[v]: names[p] for v, p in par.items()})
