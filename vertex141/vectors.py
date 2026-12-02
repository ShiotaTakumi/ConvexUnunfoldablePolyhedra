"""Exact vector helpers and the two cap templates used by the 141-vertex construction."""
import json
from pathlib import Path

def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(factor, a):
    return tuple(factor * x for x in a)


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def det2(a, b):
    return a[0]*b[1] - a[1]*b[0]


def local_coordinates(p, rim):
    a, b, c = rim
    u, v, d = subtract(b, a), subtract(c, a), subtract(p, a)
    det = det2(u, v)
    t, r = det2(d, v) / det, det2(u, d) / det
    return t, r, d[2] - t*u[2] - r*v[2]


def read_sources(base):
    guard = base / 'weak_cap/cap.json'
    strong = base / 'strong_cap/cap.json'
    return json.loads(guard.read_text()), json.loads(strong.read_text())
