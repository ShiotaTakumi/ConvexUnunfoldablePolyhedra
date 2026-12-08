"""Remarks on the design of the 70-vertex solid, recomputed from the tables of Erik Demaine.

Not part of the argument: verify.py checks the solid as given. This script rebuilds the strong cap
and recipe.json from the tables in ../incoming/demaine-a5c5464 (coordinates published in
https://github.com/edemaine/ununfoldable-convex) and prints the angles quoted in docs/vertex70.md.

  1. The three tables have the recorded SHA-256.
  2. strong_cap/cap.json is the cap `cap_28v_3rim_stacked` (rim A, C, B and 25 interior vertices)
     with its corner A moved to CORNER * A; nothing else is changed. Its edges are numbered with
     the rim first.
  3. The frame: the axis of the half-turn is tilted (axis_k) until the angle of the triangle
     c r1 d at r1 is ALPHA degrees (bisection in double precision, then a rational with a small
     denominator; from there on everything is exact).
  4. The weak-cap template of recipe.json is the small part ("blocker", vertices 4 to 11 and the rim
     C, r, A) of the bottom cap of the 87-vertex solid of that repository: its plan as it is, its
     heights measured from the plane of its own rim, and its far corner (C, here called Y) moved to
     where the triangle c r1 d has its corner c, so that the affine map onto that triangle is a
     similarity up to the rounding of a square root.

Usage:  python design.py
"""
from fractions import Fraction as F
from hashlib import sha256
import json
import math

from construct import HEIGHT_EXPONENT, HERE, cross, dot, half_turn_of, read_json, sub

SOURCE = HERE.parent / 'incoming/demaine-a5c5464'
SOURCES = {'cap_28v_3rim_stacked.tables.json': '39161490a90e71fd4b3dbf0d54a24478f093dd64da28351be42832bb996820a1',
           'cap_28v_3rim_zerodeg3.tables.json': '2694d987f1f0b0899d7ab9e8c77531da185a3dad3a8a33e0c85833fb78b81c6f',
           'polyhedron_87v_bot_cap.rows.json': 'a148e092939aeefba80263d10b7d8884f537710c79cf69c50f87c2643d40994b'}
CORNER, ALPHA = 20, 170.0
STRONG_NAMES = ('A,C,B,r,l,s_l,GlA_d,GlA_A0,GlA_A1,GlA_A2,GlA_B0,GlA_B1,GlA_B2,GlB_d,GlB_A0,GlB_A1,GlB_A2,GlB_B0,GlB_B1,'
                'GlB_B2,w_H2,H_d,H_A0,H_A1,H_A2,H_B0,H_B1,H_B2').split(',')
WEAK_NAMES = ['Y', 'r', 's', 't4', 't5', 't6', 't7', 't8', 't9', 't10', 't11']


def edge_order(points, faces):
    """The numbering of the edges of the cap: the rim edges (0,1), (1,2), (0,2) first."""
    n = len(points)
    keys = {tuple(sorted((f[i], f[(i + 1) % 3]))) for f in faces for i in range(3)}
    rim = [(0, 1), (1, 2), (0, 2)]
    order = [0, 1, 2] + sorted(range(3, n), key=lambda v: (points[v][0] + points[v][1], v))
    rank = {v: i for i, v in enumerate(order)}
    rest = sorted((e for e in keys if e not in rim),
                  key=lambda e: (max(rank[e[0]], rank[e[1]]), min(rank[e[0]], rank[e[1]])))
    return rim + rest


def strong_cap():
    d = json.loads((SOURCE / 'cap_28v_3rim_stacked.tables.json').read_text())
    P = [(F(a), F(b)) for a, b in d['P']]
    P[0] = (P[0][0] * CORNER, P[0][1] * CORNER)
    points = [(x, y, F(z)) for (x, y), z in zip(P, d['Z'], strict=True)]
    return dict(names=STRONG_NAMES, points=[[str(x) for x in p] for p in points], faces=[list(f) for f in d['faces']],
                edges=[list(e) for e in edge_order(points, [tuple(f) for f in d['faces']])])


def weak_source():
    """The blocker in the frame r = (0, 0), A = (10, 0), with heights over the plane of its own rim
    (C, A, r): points in the order Y (= C), r, s (= A), then the vertices 4 to 11; and its 17 faces."""
    rows = json.loads((SOURCE / 'polyhedron_87v_bot_cap.rows.json').read_text())
    tri = json.loads((SOURCE / 'polyhedron_87v_bot_cap.t3_faces.json').read_text())
    row = {r[0]: (F(r[1]), F(r[2]), F(r[3])) for r in rows}
    C, A, r = row[2], row[0], row[3]
    assert r[:2] == (0, 0) and A[:2] == (10, 0)
    det = (A[0]-C[0])*(r[1]-C[1]) - (A[1]-C[1])*(r[0]-C[0])
    ell = lambda p: ((A[0]-C[0])*(p[1]-C[1]) - (A[1]-C[1])*(p[0]-C[0])) / det      # 0 at C and A, 1 at r
    order = [2, 3, 0, *range(4, 12)]
    new = {v: i for i, v in enumerate(order)}
    points = [(row[v][0], row[v][1], row[v][2] - ell(row[v])) for v in order]
    assert all(p[2] == 0 for p in points[:3]) and all(p[2] > 0 for p in points[3:])
    return points, [tuple(new[v] for v in f) for f in tri['faces']]


def root(x, bits=320):
    """A rational within 2^-bits (relative) of the square root of the rational x."""
    shift = 2 * bits + 2 * max(0, x.denominator.bit_length() - x.numerator.bit_length())
    return F(math.isqrt(x.numerator * (1 << shift) // x.denominator), 1 << (shift // 2))


def angle(a, o, b):
    u, v = sub(a, o), sub(b, o)
    n = cross(u, v)
    return math.degrees(math.atan2(math.sqrt(float(dot(n, n))), float(dot(u, v))))


def make_recipe(cap):
    c, r1, r2 = [(F(x), F(y), F(0)) for x, y, _ in cap['points'][:3]]
    hub = tuple(map(F, cap['points'][3][:2])) + (F(0),)
    far = lambda k: half_turn_of(k, r1, r2)(c)
    lo, hi = 0.0, 1.0                       # alpha decreases as |k| grows; k < 0 puts d below the plane of cap 0
    assert angle(c, r1, far(F(0))) > ALPHA > angle(c, r1, far(F(-1)))
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if angle(c, r1, far(F(-mid))) > ALPHA else (lo, mid)
    k = -F(lo).limit_denominator(10**6)
    d = far(k)
    assert d[2] < 0
    u, v = sub(c, r1), sub(d, r1)
    n = cross(u, v)                          # outward normal of the face (r1, c, d)
    centre = tuple(sum(p[i] for p in (c, r1, r2, d)) / 4 for i in range(3))
    assert dot(n, sub(centre, r1)) < 0
    q2 = dot(v, v)
    points, faces = weak_source()
    plan = lambda p: (p[0], p[1], F(0))      # the angles of the template are those of its plan
    gamma0 = angle(plan(points[0]), plan(points[1]), plan(points[3]))
    points[0] = (10 * dot(u, v) / q2, -10 * root(dot(n, n)) / q2, F(0))
    length = root(q2) / 10 / root(dot(n, n))
    recipe = dict(squeeze_exponent=-HEIGHT_EXPONENT, corner_factor=str(CORNER), axis_k=str(k),
                  weak_points=[[str(x) for x in p] for p in points], weak_faces=[list(f) for f in faces],
                  weak_column=[str(x * length) for x in n], weak_names=WEAK_NAMES)
    info = {'alpha (weak cap at r1)': angle(c, r1, d), 'beta (guard face A C r at r1)': angle(c, r1, hub),
            'gamma (vertex t4 seen from r, measured from r Y)': angle(plan(points[0]), plan(points[1]), plan(points[3])),
            'gamma in the source': gamma0, 'strong cap at r1': angle(c, r1, r2), 'strong cap at r2': angle(c, r2, r1),
            'strong cap at c': angle(r1, c, r2), '|r1 c| / |r1 d|': math.sqrt(float(dot(u, u) / q2))}
    return recipe, info


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    for name, digest in SOURCES.items():
        assert sha256((SOURCE / name).read_bytes().rstrip(b'\n')).hexdigest() == digest, name
    print('The three tables of incoming/demaine-a5c5464 have the recorded SHA-256.')
    cap = strong_cap()
    assert cap == read_json(HERE / 'strong_cap/cap.json')
    print(f'strong_cap/cap.json is cap_28v_3rim_stacked with its corner A at {CORNER} times its place.')
    recipe, info = make_recipe(cap)
    assert recipe == read_json(HERE / 'recipe.json')
    print('recipe.json is rebuilt exactly (axis_k = %s; the weak-cap template is the blocker with its far corner moved).'
          % recipe['axis_k'])
    for key, value in info.items():
        print('  %-52s %.4f' % (key, value))
    print('  gamma + beta = %.3f > 270' % (info['gamma (vertex t4 seen from r, measured from r Y)']
                                         + info['beta (guard face A C r at r1)']))
