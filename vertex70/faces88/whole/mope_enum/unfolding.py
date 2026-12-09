"""部分展開の厳密な配置。出発面 f_0 を 3 次元のもとの位置に置いたまま、道の面を蝶番のまわりに回して
f_0 の平面に倒す。座標は区間（mpmath.iv）と厳密な値（field.QF）の 2 通りで持ち、厳密な値は必要に
なったときだけ計算する。

蝶番の回転：面 p（道の 1 つ前）と面 g の共有辺 e = v − u のまわりの回転 Rot で、g の外向きの単位法線を
p の外向きの単位法線に移すもの（向きをそろえた多面体では、これで g が共有辺の反対側に来る）。

    Rot = c I + S [e]_× + (1 − c) e eᵀ / |e|²,
    c = (n_p · n_g) / (|n_p| |n_g|),   S = e · (n_g × n_p) / (|e|² |n_p| |n_g|)

n_p, n_g は整数の法線なので、1/(|n_p||n_g|) = √N_p √N_g / (N_p N_g) だけが無理数。
もとの位置での変換 R(x) = Rot (x − u) + u を、道に沿って M_j = M_{j−1} ∘ R_j と合成する。

f_0 の平面の 2 次元座標：p0 = f_0 の頂点 0、a = 頂点 1 − p0、b = a と 1 次独立な頂点 − p0（(a × b)·n_0 > 0
になる向き）として、点 x = p0 + α a + β b の (α, β)。この座標は有理数の 1 次式で、向き（反時計回り）を保つ。
"""
from fractions import Fraction

from mpmath import iv

from .field import QF
from .polyhedron import cross, dot, sub


def _ivq(x):
    x = Fraction(x)
    return iv.mpf(x.numerator) / x.denominator


def _matmul(A, B):
    return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j] for j in range(3)] for i in range(3)]


def _matvec(A, x):
    return [A[i][0] * x[0] + A[i][1] * x[1] + A[i][2] * x[2] for i in range(3)]


class Point:
    """展開図の上の点。iv は区間の (α, β)。exact() で厳密な (α, β)（QF の組）。"""

    __slots__ = ("iv", "_exact", "_getter", "vertex", "depth")

    def __init__(self, ivxy, getter, vertex, depth):
        self.iv = ivxy
        self._exact = None
        self._getter = getter
        self.vertex = vertex
        self.depth = depth

    def exact(self):
        if self._exact is None:
            self._exact = self._getter()
        return self._exact


def same_point(P, X):
    """P と X が厳密に同じ点か。"""
    for t in range(2):
        if P.iv[t].b < X.iv[t].a or X.iv[t].b < P.iv[t].a:
            return False
    pe, xe = P.exact(), X.exact()
    return (pe[0] - xe[0]).is_zero() and (pe[1] - xe[1]).is_zero()


class Stats:
    exact_orient = 0     # 区間で決まらず、厳密に計算した向きの数
    exact_zero = 0       # そのうち 0 だったもの（同じ点による 0 を含む）


def orient_sign(P, Q, X):
    """P→Q→X の向きの厳密な符号。まず区間、決まらなければ同じ点かどうか、最後は体の演算。"""
    v = (Q.iv[0] - P.iv[0]) * (X.iv[1] - P.iv[1]) - (Q.iv[1] - P.iv[1]) * (X.iv[0] - P.iv[0])
    if v.a > 0:
        return 1
    if v.b < 0:
        return -1
    Stats.exact_orient += 1
    if same_point(P, X) or same_point(Q, X):
        Stats.exact_zero += 1
        return 0
    p, q, x = P.exact(), Q.exact(), X.exact()
    w = (q[0] - p[0]) * (x[1] - p[1]) - (q[1] - p[1]) * (x[0] - p[0])
    s = w.sign()
    if s == 0:
        Stats.exact_zero += 1
    return s


class PathUnfolder:
    """出発面 base から道を伸ばしながら、各面の配置（区間と、必要なら厳密）を持つ。"""

    def __init__(self, P, base):
        self.P = P
        vs = P.faces[base]
        V = P.V
        self.p0 = V[vs[0]]
        a = sub(V[vs[1]], self.p0)
        n0 = P.normal[base]
        b = None
        for v in vs[2:]:
            c = sub(V[v], self.p0)
            s = dot(n0, cross(a, c))
            if s != 0:
                b = c if s > 0 else [-x for x in c]
                break
        aa, ab, bb = dot(a, a), dot(a, b), dot(b, b)
        D = aa * bb - ab * ab
        self.a, self.b = a, b
        self.ra = [(a[i] * bb - b[i] * ab) / D for i in range(3)]     # α = ra · (x − p0)
        self.rb = [(b[i] * aa - a[i] * ab) / D for i in range(3)]     # β = rb · (x − p0)
        self.ra_iv = [_ivq(x) for x in self.ra]
        self.rb_iv = [_ivq(x) for x in self.rb]
        one, zero = Fraction(1), Fraction(0)
        I3 = [[one if i == j else zero for j in range(3)] for i in range(3)]
        # 深さ j の状態：(面, 蝶番, 区間の (A, t), 厳密な (A, t) または None)
        self.faces = [base]
        self.hinges = [None]
        self.iv_state = [([[_ivq(x) for x in row] for row in I3], [iv.mpf(0)] * 3)]
        self.ex_state = [([[QF.of(x) for x in row] for row in I3], [QF()] * 3)]
        self._pts = [None]

    def depth(self):
        return len(self.faces) - 1

    # ------------------------------------------------------------------ 蝶番
    def _rotation(self, e, p, g, exact):
        """蝶番 e（面 p と g の共有辺）の回転 (Rot, t)。R(x) = Rot x + t。"""
        P = self.P
        u, v = P.edges[e]
        U, Vv = P.V[u], P.V[v]
        ev = sub(Vv, U)
        E2 = dot(ev, ev)
        np_, ng = P.normal[p], P.normal[g]
        cn = dot(np_, ng)
        sn = Fraction(dot(ev, cross(ng, np_)), 1) / E2
        if exact:
            inv = P.sqrtN[p] * P.sqrtN[g] * Fraction(1, P.N[p] * P.N[g])
            c = inv * cn
            S = inv * sn
            one = QF.of(1)
            conv = QF.of
        else:
            inv = 1 / (iv.sqrt(iv.mpf(P.N[p])) * iv.sqrt(iv.mpf(P.N[g])))
            c = inv * _ivq(cn)
            S = inv * _ivq(sn)
            one = iv.mpf(1)
            conv = _ivq
        ex = [[0, -ev[2], ev[1]], [ev[2], 0, -ev[0]], [-ev[1], ev[0], 0]]
        Rot = []
        for i in range(3):
            row = []
            for j in range(3):
                x = S * conv(ex[i][j]) + (one - c) * conv(ev[i] * ev[j] / E2)
                if i == j:
                    x = x + c
                row.append(x)
            Rot.append(row)
        Uc = [conv(x) for x in U]
        RU = _matvec(Rot, Uc)
        t = [Uc[i] - RU[i] for i in range(3)]
        return Rot, t

    def push(self, e, g):
        p = self.faces[-1]
        A, t = self.iv_state[-1]
        Rot, tr = self._rotation(e, p, g, exact=False)
        A2 = _matmul(A, Rot)
        At = _matvec(A, tr)
        t2 = [At[i] + t[i] for i in range(3)]
        self.faces.append(g)
        self.hinges.append(e)
        self.iv_state.append((A2, t2))
        self.ex_state.append(None)
        self._pts.append(None)

    def pop(self):
        self.faces.pop()
        self.hinges.pop()
        self.iv_state.pop()
        self.ex_state.pop()
        self._pts.pop()

    def _exact_state(self, j):
        if self.ex_state[j] is None:
            A, t = self._exact_state(j - 1)
            Rot, tr = self._rotation(self.hinges[j], self.faces[j - 1], self.faces[j], exact=True)
            A2 = _matmul(A, Rot)
            At = _matvec(A, tr)
            self.ex_state[j] = (A2, [At[i] + t[i] for i in range(3)])
        return self.ex_state[j]

    # ------------------------------------------------------------------ 点
    def _coords_iv(self, j, x):
        A, t = self.iv_state[j]
        X = _matvec(A, [_ivq(c) for c in x])
        d = [X[i] + t[i] - _ivq(self.p0[i]) for i in range(3)]
        return (sum((self.ra_iv[i] * d[i] for i in range(3)), iv.mpf(0)),
                sum((self.rb_iv[i] * d[i] for i in range(3)), iv.mpf(0)))

    def _coords_exact(self, j, x):
        A, t = self._exact_state(j)
        X = _matvec(A, [QF.of(c) for c in x])
        d = [X[i] + t[i] - self.p0[i] for i in range(3)]
        al, be = QF(), QF()
        for i in range(3):
            al = al + d[i] * self.ra[i]
            be = be + d[i] * self.rb[i]
        return (al, be)

    def points(self, j):
        """深さ j の面の頂点（頂点番号 → Point）。"""
        if self._pts[j] is None:
            f = self.faces[j]
            out = {}
            for v in self.P.faces[f]:
                x = self.P.V[v]
                if j == 0:
                    d = sub(x, self.p0)
                    al = sum((self.ra[i] * d[i] for i in range(3)), Fraction(0))
                    be = sum((self.rb[i] * d[i] for i in range(3)), Fraction(0))
                    exact = (QF.of(al), QF.of(be))
                    pt = Point((_ivq(al), _ivq(be)), (lambda ex=exact: ex), v, j)
                    pt._exact = exact
                else:
                    pt = Point(self._coords_iv(j, x), (lambda jj=j, xx=x: self._coords_exact(jj, xx)), v, j)
                out[v] = pt
            self._pts[j] = out
        return self._pts[j]

    def triangles(self, j):
        pts = self.points(j)
        return [(tri, [pts[v] for v in tri]) for tri in self.P.tris[self.faces[j]]]

    def to_3d(self, al, be):
        """f_0 の平面の (α, β) を 3 次元の点に。"""
        return [self.p0[i] + al * self.a[i] + be * self.b[i] for i in range(3)]
