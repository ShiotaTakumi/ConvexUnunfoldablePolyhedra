"""Reconstruct the asymmetric 101-vertex tetrahedron in rational coordinates."""
import argparse
from fractions import Fraction
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RIMS = ((0, 1, 3), (2, 3, 1), (0, 1, 2), (2, 3, 0))
HEIGHT_DENOMINATOR = 1 << 528


def qpoint(row):
    return tuple(Fraction(x) for x in row)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(q, v):
    return tuple(q * x for x in v)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def half_turn(point, h):
    """The half-turn about the line through the midpoint of BD in direction (1,1,h)."""
    b, d = (Fraction(1), Fraction(0), Fraction(0)), (Fraction(0), Fraction(1), Fraction(0))
    midpoint = scale(Fraction(1, 2), add(b, d))
    x = sub(point, midpoint)
    axis = (Fraction(1), Fraction(1), h)
    return add(sub(midpoint, x), scale(2 * dot(axis, x) / dot(axis, axis), axis))


def planar_coordinates(point, source):
    p0, p1, p2 = source[:3]
    dx1, dy1 = p1[0] - p0[0], p1[1] - p0[1]
    dx2, dy2 = p2[0] - p0[0], p2[1] - p0[1]
    det = dx1 * dy2 - dy1 * dx2
    assert det and p0[2] == p1[2] == p2[2] == 0
    x, y = point[0] - p0[0], point[1] - p0[1]
    return ((x * dy2 - y * dx2) / det,
            (dx1 * y - dy1 * x) / det)


def map_weak(point, source, rim, column):
    u, v = planar_coordinates(point, source)
    a, b, c = rim
    planar = add(a, add(scale(u, sub(b, a)), scale(v, sub(c, a))))
    return add(planar, scale(point[2], column))


def orient(face, points, center):
    x, y, z = (points[i] for i in face[:3])
    normal = (sub(y, x)[1] * sub(z, x)[2] - sub(y, x)[2] * sub(z, x)[1],
              sub(y, x)[2] * sub(z, x)[0] - sub(y, x)[0] * sub(z, x)[2],
              sub(y, x)[0] * sub(z, x)[1] - sub(y, x)[1] * sub(z, x)[0])
    return list(reversed(face)) if dot(normal, sub(center, x)) > 0 else list(face)


def read(path):
    return json.loads(path.read_text())


def construct():
    recipe = read(HERE / 'recipe.json')
    a = qpoint(recipe['a'])
    other_corner = qpoint(recipe['ct'])
    axis = Fraction(recipe['h'])
    c = half_turn(other_corner, axis)
    frame = [a, (Fraction(1), Fraction(0), Fraction(0)), c,
             (Fraction(0), Fraction(1), Fraction(0))]
    center = scale(Fraction(1, 4), tuple(map(sum, zip(*frame))))
    strong = read(HERE / 'strong_cap/cap.json')
    weak = [read(HERE / name) for name in ('short.json', 'long.json')]
    points, names = frame.copy(), list('ABCD')
    facets, cell_faces, cell_vertices = [], [], []
    for cell, rim in enumerate(RIMS):
        source = strong if cell < 2 else weak[cell - 2]
        # The last point and face of a weak template are its guard, which is not part of the cap.
        rows = source['points'] if cell < 2 else source['points'][:-1]
        faces = source['faces'] if cell < 2 else source['faces'][:-1]
        native = [(x, y, z / HEIGHT_DENOMINATOR) for x, y, z in map(qpoint, rows)]
        if cell == 0:
            local = [a, *native[1:]]
        elif cell == 1:
            local = [half_turn(p, axis) for p in [other_corner, *native[1:]]]
        else:
            column = qpoint(recipe['cols'][cell - 2])
            local = [map_weak(p, native, [frame[i] for i in rim], column) for p in native]
        assert local[:3] == [frame[i] for i in rim]
        ids = [*rim, *range(len(points), len(points) + len(local) - 3)]
        points.extend(local[3:])
        names.extend(f'{cell}:{i}' for i in range(3, len(local)))
        cell_vertices.append(ids)
        cell_faces.append(list(range(len(facets), len(facets) + len(faces))))
        facets.extend(orient([ids[i] for i in f], points, center) for f in faces)
    return dict(points=[list(map(str, p)) for p in points], names=names, facets=facets,
                faces=facets, cell_faces=cell_faces, cell_vertices=cell_vertices)


def saved():
    return json.loads(gzip.decompress((HERE / 'solid.json.gz').read_bytes()))


if __name__ == '__main__':
    sys.set_int_max_str_digits(100_000)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, nargs='?')
    args = parser.parse_args()
    solid = construct()
    assert solid == saved()
    if args.output:
        # The same bytes as the decompressed solid.json.gz.
        args.output.write_text(json.dumps(solid))
    print('All coordinates, facet cycles, cell indices and names agree for 101 vertices.')
