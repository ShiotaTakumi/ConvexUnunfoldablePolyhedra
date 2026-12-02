"""Homogeneous integer coordinates for the exact hull checks."""
from fractions import Fraction
from itertools import pairwise
from math import lcm
from flint import fmpz
from vectors import cross, dot


def edges(face):
    return pairwise((*face, face[0]))


def key(a, b):
    return tuple(sorted((a, b)))


def homogeneous(row):
    coordinates = [Fraction(x) for x in row]
    den = lcm(*(x.denominator for x in coordinates))
    return tuple(fmpz(int(x*den)) for x in coordinates) + (fmpz(den),)


def primitive(v):
    divisor = fmpz(0)
    for x in v:
        divisor = divisor.gcd(x)
    assert divisor > 0
    return tuple(x//divisor for x in v)


def direction(p, q):
    return primitive(tuple(q[i]*p[3] - p[i]*q[3] for i in range(3)))

