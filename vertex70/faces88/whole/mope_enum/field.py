"""平方根を添加した体 Q(√b_1, ..., √b_s) の厳密な演算。

部分展開の座標は、蝶番の回転のたびに cos・sin（面の法線の長さ √N_f を含む）が掛かるので、
入力が有理数でも √N_f の積の線形結合になる。ここでは、それを有理数係数の和

    x = Σ_k c_k √k      （k は基底 B の相異なる元の積、c_k は有理数）

として厳密に持つ。B は「どの 2 つも互いに素で、平方数でない正の整数」の集合（互いに素な基底）。
このとき {√k : k は B の部分集合の積} は Q 上 1 次独立（Kummer 理論。B の空でない部分集合の積は
平方数でないため）なので、

  - x = 0 ⇔ すべての c_k = 0（零の判定が厳密）
  - x ≠ 0 なら、区間演算の桁を増やしていけば必ず符号が決まる。

基底は、使う整数（法線の長さの 2 乗の分子・分母）から gcd だけで作る（素因数分解は要らない）。
"""
from fractions import Fraction
from math import gcd, isqrt

from mpmath import iv


def coprime_base(numbers):
    """正の整数の集合から、互いに素な基底を作る：どの数も基底の元のべきの積になる。"""
    work = sorted({n for n in numbers if n > 1})
    changed = True
    while changed:
        changed = False
        for i in range(len(work)):
            for j in range(i + 1, len(work)):
                a, b = work[i], work[j]
                g = gcd(a, b)
                if g > 1:
                    rest = [x for t, x in enumerate(work) if t not in (i, j)]
                    work = sorted({x for x in rest + [a // g, b // g, g] if x > 1})
                    changed = True
                    break
            if changed:
                break
    return work


class SqrtContext:
    """√r（r は正の有理数）を、基底の積の平方根で表すための文脈。"""

    def __init__(self, rationals):
        nums = []
        for r in rationals:
            r = Fraction(r)
            assert r > 0
            nums += [r.numerator, r.denominator]
        base = coprime_base(nums)
        self.base = [b for b in base if isqrt(b) ** 2 != b]      # 平方数でない元
        self.squares = [b for b in base if isqrt(b) ** 2 == b]

    def _split(self, n):
        """整数 n = q^2 * k（k は基底の相異なる元の積）の (q, k)。"""
        q, k = 1, 1
        for b in self.squares:
            while n % b == 0:
                n //= b
                q *= isqrt(b)
        for b in self.base:
            e = 0
            while n % b == 0:
                n //= b
                e += 1
            if e:
                q *= b ** (e // 2)
                if e % 2:
                    k *= b
        if n != 1:
            raise ValueError("number not covered by the coprime base")
        return q, k

    def sqrt(self, r):
        """√r を QF で返す。"""
        r = Fraction(r)
        qa, ka = self._split(r.numerator)
        qb, kb = self._split(r.denominator)
        # √(a/b) = √a √b / b
        g = gcd(ka, kb)
        k = (ka // g) * (kb // g)
        c = Fraction(qa * qb * g, r.denominator)
        return QF({k: c})


class QF:
    """Σ c_k √k。c は {k: Fraction}（0 の項は持たない）。"""

    __slots__ = ("c",)

    def __init__(self, c=None):
        self.c = c if c is not None else {}

    @staticmethod
    def of(x):
        if isinstance(x, QF):
            return x
        x = Fraction(x)
        return QF({1: x} if x else {})

    def __add__(self, other):
        other = QF.of(other)
        c = dict(self.c)
        for k, v in other.c.items():
            w = c.get(k, 0) + v
            if w:
                c[k] = w
            else:
                c.pop(k, None)
        return QF(c)

    __radd__ = __add__

    def __neg__(self):
        return QF({k: -v for k, v in self.c.items()})

    def __sub__(self, other):
        return self + (-QF.of(other))

    def __rsub__(self, other):
        return QF.of(other) - self

    def __mul__(self, other):
        if not isinstance(other, QF):
            x = Fraction(other)
            if not x:
                return QF()
            return QF({k: v * x for k, v in self.c.items()})
        c = {}
        for k1, v1 in self.c.items():
            for k2, v2 in other.c.items():
                g = gcd(k1, k2)
                k = (k1 // g) * (k2 // g)
                w = c.get(k, 0) + v1 * v2 * g
                if w:
                    c[k] = w
                else:
                    c.pop(k, None)
        return QF(c)

    __rmul__ = __mul__

    def is_zero(self):
        return not self.c

    def __eq__(self, other):
        return (self - QF.of(other)).is_zero()

    def __hash__(self):
        return hash(frozenset(self.c.items()))

    def interval(self):
        """値を含む区間（mpmath.iv。今の iv.dps の精度）。"""
        s = iv.mpf(0)
        for k, v in self.c.items():
            t = iv.mpf(v.numerator) / v.denominator
            s += t if k == 1 else t * iv.sqrt(iv.mpf(k))
        return s

    def sign(self):
        """厳密な符号（-1, 0, 1）。0 は係数で判定し、それ以外は区間の桁を増やして決める。"""
        if not self.c:
            return 0
        if len(self.c) == 1 and 1 in self.c:
            return 1 if self.c[1] > 0 else -1
        dps = iv.dps
        try:
            while True:
                x = self.interval()
                if x.a > 0:
                    return 1
                if x.b < 0:
                    return -1
                iv.dps *= 2
        finally:
            iv.dps = dps

    def __float__(self):
        return float(self.interval().mid)

    def __repr__(self):
        return " + ".join(f"{v}*sqrt({k})" if k != 1 else f"{v}" for k, v in sorted(self.c.items())) or "0"
