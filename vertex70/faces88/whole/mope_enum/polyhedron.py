"""多面体の厳密な表現（有理数の座標）。C++ の cpp/mope/include/polyhedron.hpp と同じ約束で番号をつける。

  - 面の番号は入力の順。面の頂点列は外から見て反時計回り（隣の面と共有辺の向きが逆、符号付き体積が正）。
    逆向きなら (v0, v1, ..., vk-1) → (v0, vk-1, ..., v1) と反転する。
  - 辺の番号は、両端の頂点番号の組 (min, max) の辞書式順。
  - 座標は有理数（int、"p/q" の文字列、または float をその 2 進の値のまま有理数に直したもの）。

入力：{"V": [[x, y, z], ...], "faces": [[i, j, k, ...], ...]}（任意で "names"）。
"""
import json
from fractions import Fraction
from math import gcd

from mpmath import iv

from .field import SqrtContext


def to_fraction(x):
    if isinstance(x, str):
        return Fraction(x)
    if isinstance(x, float):
        return Fraction(x)          # 2 進の値のまま
    return Fraction(x)


def sub(a, b):
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def newell(P):
    """多角形の面積ベクトルの 2 倍（Newell の方法。平面の多角形なら厳密に法線方向）。"""
    n = [Fraction(0)] * 3
    k = len(P)
    for i in range(k):
        a, b = P[i], P[(i + 1) % k]
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return n


def integer_direction(v):
    """有理数のベクトルと同じ向きの、成分が互いに素な整数ベクトル。"""
    den = 1
    for x in v:
        den = den * x.denominator // gcd(den, x.denominator)
    w = [int(x * den) for x in v]
    g = 0
    for x in w:
        g = gcd(g, abs(x))
    return [x // g for x in w]


class Polyhedron:
    def __init__(self, V, faces, names=None):
        self.V = [[to_fraction(c) for c in p] for p in V]
        self.n = len(self.V)
        self.names = list(names) if names else [str(i) for i in range(self.n)]
        self.faces = [list(f) for f in faces]
        self.m = len(self.faces)
        self.reversed = self._orient()
        self._edges()
        self._geometry()

    @classmethod
    def load(cls, path):
        d = json.load(open(path))
        return cls(d["V"], d["faces"], d.get("names"))

    # ---------------------------------------------------------------- 組合せ
    def _orient(self):
        owner = {}
        for f, vs in enumerate(self.faces):
            for t in range(len(vs)):
                a, b = vs[t], vs[(t + 1) % len(vs)]
                owner.setdefault((min(a, b), max(a, b)), []).append(f)
        if any(len(x) != 2 for x in owner.values()):
            raise ValueError("every edge must belong to exactly two faces")
        done = [False] * self.m
        done[0] = True
        stack = [0]
        while stack:
            f = stack.pop()
            vs = list(self.faces[f])
            for t in range(len(vs)):
                a, b = vs[t], vs[(t + 1) % len(vs)]
                for g in owner[(min(a, b), max(a, b))]:
                    if g == f or done[g]:
                        continue
                    ws = self.faces[g]
                    if any(ws[s] == a and ws[(s + 1) % len(ws)] == b for s in range(len(ws))):
                        self.faces[g] = [ws[0]] + ws[1:][::-1]
                    done[g] = True
                    stack.append(g)
        if not all(done):
            raise ValueError("the dual graph is not connected")
        vol = Fraction(0)
        for vs in self.faces:
            for t in range(1, len(vs) - 1):
                vol += dot(self.V[vs[0]], cross(self.V[vs[t]], self.V[vs[t + 1]]))
        if vol < 0:
            self.faces = [[vs[0]] + vs[1:][::-1] for vs in self.faces]
            return True
        return False

    def _edges(self):
        keys = sorted({(min(vs[t], vs[(t + 1) % len(vs)]), max(vs[t], vs[(t + 1) % len(vs)]))
                       for vs in self.faces for t in range(len(vs))})
        self.edges = keys                                   # 辺 e = (u, v), u < v
        self.edge_id = {k: i for i, k in enumerate(keys)}
        self.edge_faces = [[None, None] for _ in keys]      # [u→v で辿る面, v→u で辿る面]
        self.side_edge = []                                 # 面 f の辺 verts[t]→verts[t+1] の番号
        for f, vs in enumerate(self.faces):
            row = []
            for t in range(len(vs)):
                a, b = vs[t], vs[(t + 1) % len(vs)]
                e = self.edge_id[(min(a, b), max(a, b))]
                self.edge_faces[e][0 if a < b else 1] = f
                row.append(e)
            self.side_edge.append(row)
        self.adj = [[] for _ in range(self.m)]              # 面 f の隣：(辺, 面) の列（辺の順）
        for f in range(self.m):
            for e in self.side_edge[f]:
                a, b = self.edge_faces[e]
                self.adj[f].append((e, b if a == f else a))
        self.ne = len(self.edges)

    def shared_edge(self, f, g):
        for e, h in self.adj[f]:
            if h == g:
                return e
        return None

    # ---------------------------------------------------------------- 幾何
    def _geometry(self):
        # 面の法線（整数、外向き）と平面性
        self.normal = []
        self.planar = True
        for vs in self.faces:
            P = [self.V[v] for v in vs]
            n = integer_direction(newell(P))
            self.normal.append(n)
            for p in P:
                if dot(sub(p, P[0]), n) != 0:
                    self.planar = False
        self.N = [dot(n, n) for n in self.normal]           # |n_f|^2（整数）
        self.sqrt_ctx = SqrtContext(self.N)
        self.sqrtN = [self.sqrt_ctx.sqrt(N) for N in self.N]
        self.tris = [self._triangulate(f) for f in range(self.m)]

    def orient3(self, f, a, b, c):
        """面 f の平面の中で a→b→c が反時計回り（外から見て）なら正。厳密。"""
        return dot(self.normal[f], cross(sub(b, a), sub(c, a)))

    def _triangulate(self, f):
        """耳切り（厳密）。三角形は頂点番号の 3 つ組（外から見て反時計回り）。"""
        idx = list(self.faces[f])
        P = self.V
        out = []
        while len(idx) > 3:
            m = len(idx)
            for t in range(m):
                i0, i1, i2 = idx[t - 1], idx[t], idx[(t + 1) % m]
                if self.orient3(f, P[i0], P[i1], P[i2]) <= 0:
                    continue
                ear = True
                for j in idx:
                    if j in (i0, i1, i2):
                        continue
                    if (self.orient3(f, P[i0], P[i1], P[j]) >= 0 and self.orient3(f, P[i1], P[i2], P[j]) >= 0
                            and self.orient3(f, P[i2], P[i0], P[j]) >= 0):
                        ear = False
                        break
                if ear:
                    out.append((i0, i1, i2))
                    idx.pop(t)
                    break
            else:
                raise ValueError(f"ear clipping failed on face {f}")
        out.append(tuple(idx))
        return out

    def angle(self, f, v):
        """面 f の頂点 v での内角（区間、ラジアン、0..2π）。"""
        vs = self.faces[f]
        t = vs.index(v)
        p = self.V[v]
        a = sub(self.V[vs[(t + 1) % len(vs)]], p)
        b = sub(self.V[vs[t - 1]], p)
        y = dot(self.normal[f], cross(a, b))                # = sin × |a||b||n|
        ab = dot(a, b)
        x = iv.mpf(ab.numerator) / ab.denominator * self.sqrtN[f].interval()   # = cos × |a||b||n|
        yi = iv.mpf(y.numerator) / y.denominator
        return _angle_from(x, yi)

    def angle_sum(self, v, faces):
        s = iv.mpf(0)
        for f in faces:
            s += self.angle(f, v)
        return s

    def curvature(self, v):
        faces = [f for f in range(self.m) if v in self.faces[f]]
        return 2 * iv.pi - self.angle_sum(v, faces)


def _angle_from(x, y):
    """atan2(y, x) を 0..2π に直した区間。分岐の切れ目（±π）をまたがないよう、座標を回してから atan2 を使う。"""
    if x.a > 0:                                   # 右半分：(-π/2, π/2)
        t = iv.atan2(y, x)
        if y.a >= 0:
            return t
        if y.b < 0:
            return t + 2 * iv.pi
        raise ValueError("angle too close to 0 to bound")
    if x.b < 0:                                   # 左半分：π + (-π/2, π/2)
        return iv.pi + iv.atan2(-y, -x)
    if y.a > 0:                                   # 上：π/2 + (-π/2, π/2)
        return iv.pi / 2 + iv.atan2(-x, y)
    if y.b < 0:                                   # 下：3π/2 + (-π/2, π/2)
        return 3 * iv.pi / 2 + iv.atan2(x, -y)
    raise ValueError("degenerate angle")
