"""Rebuild the rational 118-vertex polyhedron from its six frame vertices."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE
from vectors import add, cross, dot, local_coordinates, read_sources, scale, subtract

RIMS = ((0, 1, 2), (2, 3, 0), (0, 4, 3), (4, 1, 3), (2, 5, 1), (5, 3, 1))
HEIGHT_DENOMINATOR = 1 << 528


def extended_points(source, factor, count):
    points = [(Fraction(x), Fraction(y), Fraction(z) / HEIGHT_DENOMINATOR)
              for x, y, z in source["points"][:count]]
    # In both templates the two faces at the first corner meet on the line 0--3.
    points[0] = add(points[3], scale(factor, subtract(points[0], points[3])))
    return points


def map_to_rim(point, source, rim, column):
    t, u, h = local_coordinates(point, source[:3])
    a, b, c = rim
    return add(a, add(scale(t, subtract(b, a)), add(scale(u, subtract(c, a)), scale(h, column))))


def long_weak(weak):
    points = extended_points(weak, 1 << 96, 11)

    def normal(face):
        a, b, c = (points[i] for i in face[:3])
        return cross(subtract(b, a), subtract(c, a))

    # Keep r on both incident quadrilateral planes. The limiting plane is the
    # unchanged quadrilateral through vertices 5,3,6,7 across the hinge.
    first, second, limit = (weak["faces"][i] for i in (0, 4, 12))
    assert [set(face) for face in (first, second, limit)] == [
        {0, 1, 6, 3}, {1, 10, 8, 4}, {5, 3, 6, 7}]
    direction = cross(normal(first), normal(second))
    plane = normal(limit)
    t = dot(plane, subtract(points[limit[0]], points[1])) / dot(plane, direction)
    points[1] = add(points[1], scale(Fraction(31, 32) * t, direction))
    return points


def build(recipe):
    weak, strong = read_sources(BASE)
    frame = [tuple(map(Fraction, row)) for row in recipe["frame"]]
    columns = [tuple(map(Fraction, row)) for row in recipe["height_columns"]]
    large = extended_points(strong, 1, 43)
    large[0] = frame[0]
    long, short = long_weak(weak), extended_points(weak, 1, 11)
    shapes = [large, large, long, short, long, short]
    center = tuple(sum(axis) / len(frame) for axis in zip(*frame))
    points, names = frame.copy(), list("XUWTDE")
    facets, vertex_lists, face_lists = [], [], []
    for cell, (shape, ring, column) in enumerate(zip(shapes, RIMS, columns, strict=True)):
        source = strong if cell < 2 else weak
        rim = [frame[i] for i in ring]
        image = [map_to_rim(p, shape, rim, column) for p in shape]
        assert image[:3] == rim
        ids = list(ring) + list(range(len(points), len(points) + len(image) - 3))
        vertex_lists.append(ids)
        points.extend(image[3:])
        names.extend(f"{cell}:{name}" for name in source["names"][3:len(shape)])
        face_lists.append(list(range(len(facets), len(facets) + len(source["faces"]))))
        for index, f in enumerate(source["faces"]):
            face = [ids[v] for v in f]
            if cell < 2 and index == 0:
                assert f == [0, 1, 3]
                face = [ids[0], 4 + cell, ids[1], ids[3]]
            a, b, c = (points[v] for v in face[:3])
            if dot(cross(subtract(b, a), subtract(c, a)), subtract(center, a)) > 0:
                face.reverse()
            facets.append(face)
    return dict(names=names, points=[[str(x) for x in p] for p in points], facets=facets,
                faces=facets, cell_vertices=vertex_lists, cell_faces=face_lists)


if __name__ == "__main__":
    sys.set_int_max_str_digits(100_000)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = build(json.loads((HERE / "construction.json").read_text()))
    args.output.write_text(json.dumps(data))
    print(len(data["points"]), "vertices,", len(data["facets"]), "facets")
