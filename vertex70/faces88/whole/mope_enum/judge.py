"""2 つの面の内部が重なるかの厳密な判定と、MOPE の証明。

三角形に分けた 2 つの面の内部が交わる ⇔ ある三角形の組の内部が交わる（内部は開集合なので、交わりは
面積が正で、三角形の境界（測度 0）の外の点を含む）。
2 つの三角形の内部が交わらない ⇔ どちらかの三角形の辺を含む直線で、2 つが（境界での接触を許して）
分けられる（凸多角形の分離軸の定理。Minkowski 差の辺の向きは、どちらかの三角形の辺の向き）。
この判定は向き（orient_sign、厳密）の符号だけで書ける。

重なるときは、両方の三角形の真の内部にある有理点（証拠点）を作り、6 つの向きが正であることを確かめる。
"""
from fractions import Fraction

import mpmath
from mpmath import iv

from .unfolding import PathUnfolder, Point, orient_sign
from .field import QF


def separating_axis(TA, TB):
    """三角形 TA, TB（Point の 3 つ組、反時計回り）を分ける辺。なければ None（内部が交わる）。"""
    for tag, T, O in (("a", TA, TB), ("b", TB, TA)):
        for i in range(3):
            p, q, r = T[i], T[(i + 1) % 3], T[(i + 2) % 3]
            s = orient_sign(p, q, r)
            if s == 0:
                raise ValueError("degenerate triangle")
            if all(s * orient_sign(p, q, x) <= 0 for x in O):
                return (tag, i)
    return None


def _clip(poly, a, b):
    """多角形 poly を、有向直線 a→b の左側（閉）で切る（mpmath の浮動小数）。"""
    out = []
    k = len(poly)
    for i in range(k):
        p, q = poly[i], poly[(i + 1) % k]
        sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def witness(TA, TB):
    """TA と TB の真の内部に同時に入る有理点 (α, β)。見つからなければ None。"""
    with mpmath.workdps(60):
        A = [(mpmath.mpf(x.iv[0].mid), mpmath.mpf(x.iv[1].mid)) for x in TA]
        B = [(mpmath.mpf(x.iv[0].mid), mpmath.mpf(x.iv[1].mid)) for x in TB]
        poly = list(A)
        for i in range(3):
            poly = _clip(poly, B[i], B[(i + 1) % 3])
            if not poly:
                return None
        cx = sum(p[0] for p in poly) / len(poly)
        cy = sum(p[1] for p in poly) / len(poly)
        sx, sy = mpmath.nstr(cx, 50), mpmath.nstr(cy, 50)
    for digits in (4, 8, 12, 16, 24, 32, 45):
        al = Fraction(sx).limit_denominator(10 ** digits)
        be = Fraction(sy).limit_denominator(10 ** digits)
        ex = (QF.of(al), QF.of(be))
        w = Point((iv.mpf(al.numerator) / al.denominator, iv.mpf(be.numerator) / be.denominator),
                  (lambda e=ex: e), None, None)
        w._exact = ex
        if all(orient_sign(T[i], T[(i + 1) % 3], w) > 0 for T in (TA, TB) for i in range(3)):
            return al, be
    return None


class PairJudgement:
    def __init__(self, overlap, tri_a=None, tri_b=None, point=None, axes=None):
        self.overlap = overlap          # True：内部が重なる、False：重ならない
        self.tri_a = tri_a              # 重なる三角形（頂点番号）
        self.tri_b = tri_b
        self.point = point              # 証拠点 (α, β)
        self.axes = axes                # 重ならないとき：三角形の組ごとの分離する辺


def judge_end(unf, want_witness=True):
    """PathUnfolder の出発面（深さ 0）と端の面（いちばん深い面）の判定。"""
    k = unf.depth()
    A = unf.triangles(0)
    B = unf.triangles(k)
    axes = []
    for ta, TA in A:
        for tb, TB in B:
            ax = separating_axis(TA, TB)
            if ax is None:
                pt = witness(TA, TB) if want_witness else None
                if want_witness and pt is None:
                    raise RuntimeError("overlap proven but no witness point found")
                return PairJudgement(True, ta, tb, pt)
            axes.append((ta, tb, ax))
    return PairJudgement(False, axes=axes)


def check_path(P, faces, hinges):
    """道（面の列と蝶番の列）が双対グラフの単純な道であることを確かめる。"""
    if len(set(faces)) != len(faces) or len(hinges) != len(faces) - 1:
        raise ValueError("not a simple path")
    for j, e in enumerate(hinges):
        if set(P.edge_faces[e]) != {faces[j], faces[j + 1]}:
            raise ValueError(f"hinge {e} does not join faces {faces[j]} and {faces[j + 1]}")


def fixed_vertices(P, hinges):
    """すべての蝶番が通る頂点（回転で動かない頂点）。"""
    s = set(P.edges[hinges[0]])
    for e in hinges[1:]:
        s &= set(P.edges[e])
    return sorted(s)


def local_evidence(P, faces, hinges):
    """局所的な重なりの角の条件：すべての蝶番が通る頂点 v で、道の面の v での角の和 S が 2π を超え、
    両端を除いた和が 2π 未満（両端の扇形が v の近くで重なる）。満たす v があれば (v, S, 内側の和)。"""
    two_pi = 2 * iv.pi
    for v in fixed_vertices(P, hinges):
        S = P.angle_sum(v, faces)
        inner = P.angle_sum(v, faces[1:-1]) if len(faces) > 2 else None
        if S.a > two_pi.b and (inner is None or inner.b < two_pi.a):
            return v, S, inner
    return None


def certify_mope(P, faces, hinges, cache=None):
    """道 f_0..f_k が MOPE であることの証明：両端の内部が重なり、それ以外のすべての組 (i, j) が重ならない。
    返り値は dict（ok、両端の判定、重なった他の組の一覧など）。
    cache：部分列の判定の控え（{(f_i, e_{i+1}, ..., e_j): 重なるか}）。候補の間で共有すると速い。"""
    check_path(P, faces, hinges)
    if cache is None:
        cache = {}
    k = len(faces) - 1
    end = None
    bad = []
    n_pairs = 0
    for i in range(k):
        if i > 0 and all((faces[i],) + tuple(hinges[i:j]) in cache for j in range(i + 1, k + 1)):
            for j in range(i + 1, k + 1):          # すべて控えにある：配置は要らない
                n_pairs += 1
                if cache[(faces[i],) + tuple(hinges[i:j])]:
                    bad.append((i, j))
            continue
        unf = PathUnfolder(P, faces[i])
        for j in range(i + 1, k + 1):
            unf.push(hinges[j - 1], faces[j])
            if (i, j) == (0, k):
                end = judge_end(unf, want_witness=True)
                end_unf = unf
            else:
                n_pairs += 1
                key = (faces[i],) + tuple(hinges[i:j])
                if key not in cache:
                    ov = judge_end(unf, want_witness=False).overlap
                    cache[key] = ov
                    cache[(faces[j],) + tuple(reversed(hinges[i:j]))] = ov   # 逆向きの道も同じ
                if cache[key]:
                    bad.append((i, j))
    out = {"ok": bool(end.overlap and not bad), "end_overlap": end.overlap, "overlapping_inner_pairs": bad,
           "inner_pairs_checked": n_pairs}
    if end.overlap:
        al, be = end.point
        out["witness"] = {"alpha_beta": [al, be], "point3d": end_unf.to_3d(al, be),
                          "tri_a": list(end.tri_a), "tri_b": list(end.tri_b)}
    loc = local_evidence(P, faces, hinges)
    out["local"] = loc
    return out
