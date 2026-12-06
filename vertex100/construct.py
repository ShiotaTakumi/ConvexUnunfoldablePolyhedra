"""Rebuild the 100-vertex solid from recipe.json and the strong-cap template, in exact rationals.

Frame: B = (1, 0, 0), C = (0, 1, 0), A = recipe['strong_x'] (in the plane z = 0), and D = rho(B),
where rho is the half-turn about the line through the midpoint of AC with direction
(-(A - C)_y, (A - C)_x, recipe['axis_tilt']). rho exchanges A and C, and B and D.

  cap 0 (strong, rim A B C): strong_cap/cap.json with its corner x replaced by A, heights times 2^-528;
  cap 1 (strong, rim C D A): the image of cap 0 under rho;
  cap 2 (weak, rim A B D, designated edge AB): the template recipe['weak_points'] placed by the affine
        map that sends its rim to (A, B, D) and its height direction to recipe['weak_column'], heights
        times 2^-528;
  cap 3 (weak, rim C D B, designated edge CD): the image of cap 2 under rho.

Usage:  python construct.py [OUTPUT.json]
"""
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import sys

if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(1_000_000)
HERE = Path(__file__).resolve().parent
HEIGHT_EXPONENT = 528              # template heights are multiplied by 2^-528
# The rim of each cap as frame vertices (0 = A, 1 = B, 2 = C, 3 = D). Caps 0, 1 are strong, with rim
# (x, u, y) of the template; caps 2, 3 are weak, with rim (y1, y2, y3) of the template.
RIMS = ((0, 1, 2), (2, 3, 0), (0, 1, 3), (2, 3, 1))


def add(a, b): return tuple(x + y for x, y in zip(a, b))
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def scale(k, a): return tuple(k * x for x in a)
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])
def qpoint(row): return tuple(F(x) for x in row)


def half_turn(point, centre, axis):
    """The half-turn about the line through `centre` with direction `axis` (exact)."""
    x = sub(point, centre)
    return add(sub(centre, x), scale(2 * dot(axis, x) / dot(axis, axis), axis))


def read_json(path):
    raw = Path(path).read_bytes()
    return json.loads(gzip.decompress(raw) if str(path).endswith('.gz') else raw)


def planar_coordinates(point, source):
    p0, p1, p2 = source[:3]
    dx1, dy1 = p1[0] - p0[0], p1[1] - p0[1]
    dx2, dy2 = p2[0] - p0[0], p2[1] - p0[1]
    det = dx1 * dy2 - dy1 * dx2
    assert det and p0[2] == p1[2] == p2[2] == 0
    x, y = point[0] - p0[0], point[1] - p0[1]
    return (x * dy2 - y * dx2) / det, (dx1 * y - dy1 * x) / det


def place_weak(point, source, rim, column):
    u, v = planar_coordinates(point, source)
    a, b, c = rim
    return add(add(a, add(scale(u, sub(b, a)), scale(v, sub(c, a)))), scale(point[2], column))


def orient(face, points, centre):
    x, y, z = (points[i] for i in face[:3])
    return list(reversed(face)) if dot(cross(sub(y, x), sub(z, x)), sub(centre, x)) > 0 else list(face)


def axis(recipe):
    a = qpoint(recipe['strong_x'])
    c = (F(0), F(1), F(0))
    e = sub(a, c)
    return scale(F(1, 2), add(a, c)), (-e[1], e[0], F(recipe['axis_tilt']))


def build(recipe, cap):
    factor = F(1, 1 << HEIGHT_EXPONENT)
    assert recipe['squeeze_exponent'] == -HEIGHT_EXPONENT
    a, b, c = qpoint(recipe['strong_x']), (F(1), F(0), F(0)), (F(0), F(1), F(0))
    centre_axis, direction = axis(recipe)
    rho = lambda x: half_turn(x, centre_axis, direction)
    d = rho(b)
    assert a[2] == 0 and rho(c) == a and rho(a) == c and rho(d) == b
    frame = [a, b, c, d]
    centre = scale(F(1, 4), tuple(map(sum, zip(*frame))))
    native = [(x, y, z * factor) for x, y, z in map(qpoint, cap['points'])]
    assert native[1] == b and native[2] == c
    strong0 = [a, *native[1:]]
    strong1 = [rho(x) for x in strong0]
    source = [(x, y, z * factor) for x, y, z in map(qpoint, recipe['weak_points'])]
    assert source[1][:2] == (0, 0) and source[0][:2] == (1, 0)
    column = qpoint(recipe['weak_column'])
    weak0 = [place_weak(x, source, [a, b, d], column) for x in source]
    weak1 = [rho(x) for x in weak0]
    weak_faces = [tuple(f) for f in recipe['weak_faces']]
    points, names = list(frame), list('ABCD')
    facets, cell_faces, cell_vertices = [], [], []
    for cell, (rim, local, faces) in enumerate(zip(RIMS, (strong0, strong1, weak0, weak1),
                                                    (cap['faces'], cap['faces'], weak_faces, weak_faces), strict=True)):
        assert local[:3] == [frame[i] for i in rim]
        ids = [*rim, *range(len(points), len(points) + len(local) - 3)]
        points.extend(local[3:])
        local_names = cap['names'] if cell < 2 else recipe['weak_names']
        names.extend(f'{cell}:{name}' for name in local_names[3:])
        cell_vertices.append(ids)
        cell_faces.append(list(range(len(facets), len(facets) + len(faces))))
        facets.extend(orient([ids[i] for i in f], points, centre) for f in faces)
    return dict(points=[list(map(str, p)) for p in points], names=names, faces=facets, facets=facets,
                cell_faces=cell_faces, cell_vertices=cell_vertices)


def construct():
    return build(read_json(HERE / 'recipe.json'), read_json(HERE / 'strong_cap/cap.json'))


def serialize(solid):
    """The bytes stored (gzipped) in solid.json.gz."""
    return (json.dumps(solid) + '\n').encode()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O.')
    solid = construct()
    assert serialize(solid) == gzip.decompress((HERE / 'solid.json.gz').read_bytes())
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_bytes(serialize(solid))
    print('All coordinates, facet cycles, cell indices and names agree for 100 vertices.')
