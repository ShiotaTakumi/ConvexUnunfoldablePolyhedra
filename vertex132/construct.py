"""Rebuild the rational 132-vertex polyhedron from four triangular caps."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE
from vectors import add, cross, dot, local_coordinates, read_sources, scale, subtract

RIMS = ((0, 1, 2), (0, 3, 2), (2, 3, 1), (0, 1, 3))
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


def build(recipe):
    weak, strong = read_sources(BASE)
    frame = [tuple(map(Fraction, row)) for row in recipe["frame"]]
    columns = [tuple(map(Fraction, row)) for row in recipe["height_columns"]]
    factors = [Fraction(1), Fraction(1), Fraction(recipe["lambdas"][2]),
               Fraction(recipe["weak_extension"])]
    wide = extended_points(strong, 1, 43)
    first = [Fraction(x) for x in recipe["first"]]
    wide[0] = (first[0], first[1], first[2] / (1 << 528))
    shapes = [wide, wide, extended_points(strong, factors[2], 43)]
    shapes.append(extended_points(weak, factors[3], 11))
    center = tuple(sum(axis) / len(frame) for axis in zip(*frame))
    points = frame.copy()
    names = list("XUWT")
    facets, vertex_lists, face_lists = [], [], []
    for cell, (shape, rim, column) in enumerate(zip(shapes, RIMS, columns, strict=True)):
        source = strong if cell < 3 else weak
        image = [map_to_rim(point, shape, [frame[i] for i in rim], column) for point in shape]
        assert image[:3] == [frame[i] for i in rim]
        ids = list(rim) + list(range(len(points), len(points) + len(image) - 3))
        vertex_lists.append(ids)
        points.extend(image[3:])
        names.extend(f"{cell}:{name}" for name in source["names"][3:len(shape)])
        face_lists.append(list(range(len(facets), len(facets) + len(source["faces"]))))
        for local_face in source["faces"]:
            face = [ids[i] for i in local_face]
            a, b, c = (points[i] for i in face[:3])
            if dot(cross(subtract(b, a), subtract(c, a)), subtract(center, a)) > 0:
                face.reverse()
            facets.append(face)
    return dict(names=names, points=[[str(x) for x in point] for point in points], facets=facets,
                faces=facets, cell_vertices=vertex_lists, cell_faces=face_lists,
                lambdas=recipe["lambdas"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = build(json.loads((HERE / "construction.json").read_text()))
    args.output.write_text(json.dumps(result))
    print(len(result["points"]), "vertices,", len(result["facets"]), "facets")
