"""証拠点の再確認（別の導き方）。出力された mopes.jsonl と多面体だけから、各 MOPE の両端が重なることを
もう一度示す。

judge.py は 3 次元の蝶番の回転（Rodrigues の式）で面を f_0 の平面に倒すが、ここでは面ごとの直交座標
（頂点 0 を原点、頂点 0→1 を x 軸）と 2 次元の回転（共有辺を重ねる回転）を区間演算で合成する。
証拠点 w（f_0 の平面上の有理点）を f_0 の直交座標に写し、
  - w が f_0 の三角形 tri_a の真の内部にある
  - w が、道に沿って置いた f_k の三角形 tri_b の真の内部にある
ことを、6 つの向きの区間が 0 より大きいことで確かめる（証拠点は真の内部にあるので、区間だけで決まる）。

使い方：python3 -m mope_enum.recheck <polyhedron.json> <mopes.jsonl>
"""
import json
import sys
from fractions import Fraction

from mpmath import iv

from .polyhedron import Polyhedron, dot, newell, sub

iv.dps = 40


def _q(x):
    x = Fraction(x)
    return iv.mpf(x.numerator) / x.denominator


class LocalFrames:
    def __init__(self, P):
        self.P = P
        self.frames = []
        for vs in P.faces:
            p0 = [_q(c) for c in P.V[vs[0]]]
            n = [_q(c) for c in newell([P.V[v] for v in vs])]
            ln = iv.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
            n = [c / ln for c in n]
            e1 = [_q(c) for c in sub(P.V[vs[1]], P.V[vs[0]])]
            l1 = iv.sqrt(e1[0] ** 2 + e1[1] ** 2 + e1[2] ** 2)
            e1 = [c / l1 for c in e1]
            e2 = [n[1] * e1[2] - n[2] * e1[1], n[2] * e1[0] - n[0] * e1[2], n[0] * e1[1] - n[1] * e1[0]]
            self.frames.append((p0, e1, e2))

    def local(self, f, x):
        p0, e1, e2 = self.frames[f]
        d = [_q(x[i]) - p0[i] for i in range(3)]
        return (d[0] * e1[0] + d[1] * e1[1] + d[2] * e1[2], d[0] * e2[0] + d[1] * e2[1] + d[2] * e2[2])


def place_path(P, F, faces, hinges):
    """道の各面の頂点の 2 次元座標（f_0 の直交座標）。{面: {頂点: (x, y)}}。"""
    placed = {faces[0]: {v: F.local(faces[0], P.V[v]) for v in P.faces[faces[0]]}}
    for j in range(1, len(faces)):
        f, g, e = faces[j - 1], faces[j], hinges[j - 1]
        u, v = P.edges[e]
        pu, pv = placed[f][u], placed[f][v]
        qu, qv = F.local(g, P.V[u]), F.local(g, P.V[v])
        d1 = (pv[0] - pu[0], pv[1] - pu[1])
        d0 = (qv[0] - qu[0], qv[1] - qu[1])
        l = iv.sqrt(d0[0] ** 2 + d0[1] ** 2) * iv.sqrt(d1[0] ** 2 + d1[1] ** 2)
        c = (d0[0] * d1[0] + d0[1] * d1[1]) / l
        s = (d0[0] * d1[1] - d0[1] * d1[0]) / l
        out = {}
        for w in P.faces[g]:
            q = F.local(g, P.V[w])
            x, y = q[0] - qu[0], q[1] - qu[1]
            out[w] = (pu[0] + c * x - s * y, pu[1] + s * x + c * y)
        placed[g] = out
    return placed


def strictly_inside(T, w):
    for i in range(3):
        p, q = T[i], T[(i + 1) % 3]
        o = (q[0] - p[0]) * (w[1] - p[1]) - (q[1] - p[1]) * (w[0] - p[0])
        if not o.a > 0:
            return False
    return True


def recheck(P, mope):
    F = LocalFrames(P)
    faces, hinges = mope["faces"], mope["hinges"]
    placed = place_path(P, F, faces, hinges)
    w3 = [Fraction(x) for x in mope["witness"]["point"]]
    f0, fk = faces[0], faces[-1]
    # 証拠点が f_0 の平面上にあること（厳密）
    if dot(P.normal[f0], sub(w3, P.V[P.faces[f0][0]])) != 0:
        return False
    w = F.local(f0, w3)
    ta = [placed[f0][v] for v in mope["witness"]["tri_a"]]
    tb = [placed[fk][v] for v in mope["witness"]["tri_b"]]
    # 三角形が面の三角形分割の一部であること（向きも）
    if tuple(mope["witness"]["tri_a"]) not in P.tris[f0] or tuple(mope["witness"]["tri_b"]) not in P.tris[fk]:
        return False
    return strictly_inside(ta, w) and strictly_inside(tb, w)


def run(poly_path, mopes_path):
    P = Polyhedron.load(poly_path)
    ok = bad = 0
    for line in open(mopes_path):
        if line.strip():
            if recheck(P, json.loads(line)):
                ok += 1
            else:
                bad += 1
    return ok, bad


if __name__ == "__main__":
    ok, bad = run(*sys.argv[1:3])
    print(f"証拠点の再確認：{ok} 個 OK、{bad} 個 失敗")
