"""Remarks on the design of the 100-vertex solid, recomputed from recipe.json and the solid.

Not part of the argument: verify.py checks the solid as given. This script checks three facts about
how the solid was designed and prints the angles quoted in docs/vertex100.md.

  1. The weak-cap template of recipe.json is rebuilt exactly (rationals) from the weak-cap template
     of the 132- and 118-vertex solids, ../vertex118/weak_cap/cap.json:
     a. plan: the first two coordinates of its 11 vertices, in the frame with y2 at the origin and
        y1 at (1, 0); then all vertices except y1 are turned about y2 by the rational rotation
        with half-angle tangent -TURN (about -16.8 degrees), and y3 and the vertices 8, 9, 10 are
        turned about the vertex 4 by the rotation with half-angle tangent +TURN;
     b. heights: the triangulation is stacked. Starting from the rim triangle, the eight interior
        vertices are added one at a time, each strictly inside a face of the triangulation built so
        far (ORDER). The first of them gets the height 1 (before the height factor); each later
        one is put above its face at exactly half of the largest height that keeps the surface
        convex across the three edges of that face.
  2. The rim A B D of cap 2 is similar to the rim of the template, up to a relative error 2^-200
     (the frame was solved for this with rounded rationals).
  3. The height vector of cap 2 is orthogonal to the plane A B D up to a relative error 2^-250.

Usage:  python design.py
"""
from fractions import Fraction as F
import math

from construct import HERE, cross, dot, qpoint, read_json, sub

# (vertex, the face it is stacked on), in the numbering of recipe['weak_points']
ORDER = [(3, (0, 1, 2)), (4, (1, 2, 3)), (5, (3, 1, 4)), (6, (3, 1, 5)), (7, (1, 5, 6)),
         (8, (1, 2, 4)), (9, (1, 2, 8)), (10, (8, 1, 9))]
# tan(8.4 degrees) as a double-precision number: the turns are by about 16.8 degrees
TURN = F(5320269867678141, 36028797018963968)
PUBLISHED = HERE.parent / 'vertex118/weak_cap/cap.json'


def rotation(t):
    """The rational rotation (cos, sin) with half-angle tangent t."""
    return (1 - t*t) / (1 + t*t), 2*t / (1 + t*t)


def turn(p, centre, cs):
    c, s = cs
    x, y = p[0] - centre[0], p[1] - centre[1]
    return (centre[0] + c*x - s*y, centre[1] + s*x + c*y)


def turned_plan():
    """The plan of the weak-cap template of this solid, from the published template."""
    published = read_json(PUBLISHED)
    P = [qpoint(p) for p in published['points']][:11]
    y1, y2 = P[0], P[1]
    e = (y1[0] - y2[0], y1[1] - y2[1])
    n = e[0]**2 + e[1]**2
    Q = [(((p[0]-y2[0])*e[0] + (p[1]-y2[1])*e[1]) / n, (-(p[0]-y2[0])*e[1] + (p[1]-y2[1])*e[0]) / n) for p in P]
    assert Q[1] == (0, 0) and Q[0] == (1, 0) and Q[2][1] < 0
    R = [Q[0], Q[1]] + [turn(p, Q[1], rotation(-TURN)) for p in Q[2:]]
    for i in (2, 8, 9, 10):
        R[i] = turn(R[i], R[4], rotation(TURN))
    return R, published['names'][:11]


def plane_z(Q, a, b, c, x, y):
    n = cross(sub(Q[b], Q[a]), sub(Q[c], Q[a]))
    return Q[a][2] - (n[0]*(x - Q[a][0]) + n[1]*(y - Q[a][1])) / n[2]


def strictly_inside(Q, host, p):
    a, b, c = (Q[i] for i in host)
    o = [(v[0]-u[0])*(p[1]-u[1]) - (v[1]-u[1])*(p[0]-u[0]) for u, v in ((a, b), (b, c), (c, a))]
    return all(x > 0 for x in o) or all(x < 0 for x in o)


def stack(plan, first_height):
    """Heights by stacking, and the resulting triangles."""
    Q = [(p[0], p[1], F(0)) for p in plan]
    faces = {frozenset((0, 1, 2)): (0, 1, 2)}
    for v, host in ORDER:
        key = frozenset(host)
        assert key in faces and strictly_inside(Q, host, Q[v]), (v, host)
        if v == 3:
            z = first_height
        else:
            base = plane_z(Q, *host, Q[v][0], Q[v][1])
            bounds = [plane_z(Q, *faces[f], Q[v][0], Q[v][1]) - base
                      for i in range(3) for f in faces
                      if frozenset((host[i], host[(i + 1) % 3])) <= f and f != key]
            assert bounds and min(bounds) > 0
            z = base + min(bounds) / 2
        Q[v] = (Q[v][0], Q[v][1], z)
        del faces[key]
        for i in range(3):
            t = (host[i], host[(i + 1) % 3], v)
            faces[frozenset(t)] = t
    return Q, sorted(faces.values())


def angle(apex, p, q):
    u, v = sub(p, apex), sub(q, apex)
    return math.degrees(math.acos(float(dot(u, v)) / math.sqrt(float(dot(u, u)) * float(dot(v, v)))))


def main():
    recipe = read_json(HERE / 'recipe.json')
    template = [qpoint(p) for p in recipe['weak_points']]
    names = recipe['weak_names']
    assert template[1] == (0, 0, 0) and template[0] == (1, 0, 0) and template[2][2] == 0
    assert template[3][2] == 1
    plan, published_names = turned_plan()
    assert published_names == names
    assert abs(math.degrees(2 * math.atan(float(TURN))) - recipe['phi_degrees']) < 1e-9
    assert recipe['phi_degrees'] == recipe['hinge_degrees'] == 16.8
    assert [p[:2] for p in template] == plan
    points, triangles = stack(plan, F(1))
    assert points == template
    assert triangles == sorted(tuple(f) for f in recipe['weak_faces'])
    print('1. The weak-cap template is rebuilt exactly from ../vertex118/weak_cap/cap.json: its plan by the '
          'two turns, its heights by the stacking of ORDER with the half-height rule.')

    solid = read_json(HERE / 'solid.json.gz')
    P = [qpoint(p) for p in solid['points']]
    a, b, c, d = P[:4]
    u, w = sub(a, b), sub(d, b)
    s = template[2]
    residual = (dot(w, u) / dot(u, u) - s[0], dot(w, w) / dot(u, u) - (s[0]**2 + s[1]**2))
    assert all(abs(x) * 2**200 < 1 for x in residual)
    print('2. The rim ABD is similar to the rim of the template up to 2^-200.')
    column = qpoint(recipe['weak_column'])
    for e in (u, w):
        assert dot(column, e)**2 * 2**500 < dot(column, column) * dot(e, e)
    print('3. The height vector of cap 2 is orthogonal to the plane ABD up to 2^-250; its length is '
          f'{math.sqrt(float(dot(column, column)) / float(dot(u, u))):.12f} times |AB|.')

    guard = solid['facets'][solid['cell_faces'][0][0]]
    tip, = set(guard) - {0, 1}
    assert solid['names'][tip] == '0:r' and names[4] == 'part7_y'
    r0 = P[tip]
    anchor = P[solid['cell_vertices'][2][4]]
    theta, alpha = angle(b, a, c), angle(b, a, d)
    gamma, beta = angle(b, a, anchor), angle(b, a, r0)
    print('Angles in degrees (double precision):')
    print(f'  strong cap 0: at B {theta:.4f}, at A {angle(a, b, c):.4f}, at C {angle(c, a, b):.4f}')
    print(f'  weak cap 2:   at B {alpha:.4f}; from BA to the vertex {names[4]} seen from B {gamma:.4f}')
    print(f'  guard A B r0: at B {beta:.4f}; the sum of the last two {gamma + beta:.4f}')
    print(f'  face angles at B: {theta:.4f} + {alpha:.4f} + {angle(b, c, d):.4f} = '
          f'{theta + alpha + angle(b, c, d):.4f}')
    length = lambda p, q: math.sqrt(float(dot(sub(p, q), sub(p, q))))
    print('Lengths (double precision): ' + ', '.join(
        f'{x}{y} {length(P[i], P[j]):.6g}' for (x, i), (y, j) in
        [(('A', 0), ('B', 1)), (('A', 0), ('C', 2)), (('A', 0), ('D', 3)),
         (('B', 1), ('C', 2)), (('B', 1), ('D', 3)), (('C', 2), ('D', 3))]))
    print(f'  |BD| / |AB| = {length(b, d) / length(a, b):.4g}; |B r0| / |AB| = {length(b, r0) / length(a, b):.4g}')

    def dihedral(p, q, r, t):
        e = sub(q, p)
        n1, n2 = cross(e, sub(r, p)), cross(e, sub(t, p))
        return math.degrees(math.acos(float(dot(n1, n2)) / math.sqrt(float(dot(n1, n1)) * float(dot(n2, n2)))))
    print('Dihedral angles of the frame in degrees (double precision): ' + ', '.join(
        f'{x} {dihedral(*(P[i] for i in ids)):.4g}' for x, ids in
        (('AB', (0, 1, 2, 3)), ('AC', (0, 2, 1, 3)), ('AD', (0, 3, 1, 2)),
         ('BC', (1, 2, 0, 3)), ('BD', (1, 3, 0, 2)), ('CD', (2, 3, 0, 1)))))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    main()
