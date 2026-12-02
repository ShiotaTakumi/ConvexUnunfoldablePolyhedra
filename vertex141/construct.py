"""Rebuild the rational 141-vertex polyhedron from its five rim vertices."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE
from vectors import add, cross, dot, local_coordinates, read_sources, scale, subtract

# The frame vertices are X, U, W, D, T. The first cap also uses D on its rim.
RIMS = ((0, 1, 2), (0, 4, 2), (2, 4, 1), (0, 3, 4), (3, 1, 4))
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
    factors = list(map(Fraction, recipe["lambdas"])) + [Fraction(recipe["weak_extension"]), Fraction(1)]
    center = tuple(sum(axis) / len(frame) for axis in zip(*frame))
    points = frame.copy()
    names = list("XUWDT")
    facets, vertex_lists, face_lists = [], [], []
    for cell, (rim, column, factor) in enumerate(zip(RIMS, columns, factors, strict=True)):
        source = strong if cell < 3 else weak
        local = extended_points(source, factor, 43 if cell < 3 else 11)
        destination = [frame[i] for i in rim]
        image = [map_to_rim(p, local, destination, column) for p in local]
        assert image[:3] == destination
        ids = list(rim) + list(range(len(points), len(points) + len(image) - 3))
        vertex_lists.append(ids)
        points.extend(image[3:])
        names.extend(f"{cell}:{name}" for name in source["names"][3:len(local)])
        face_lists.append(list(range(len(facets), len(facets) + len(source["faces"]))))
        for j, local_face in enumerate(source["faces"]):
            face = [ids[v] for v in local_face]
            if cell == 0 and j == 0:
                assert face == [0, 1, ids[3]]
                face = [0, 3, 1, ids[3]]
            a, b, c = (points[v] for v in face[:3])
            if dot(cross(subtract(b, a), subtract(c, a)), subtract(center, a)) > 0:
                face.reverse()
            facets.append(face)
    return dict(names=names, points=[[str(x) for x in p] for p in points], facets=facets,
                faces=facets, cell_vertices=vertex_lists, cell_faces=face_lists,
                lambdas=recipe["lambdas"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = build(json.loads((HERE / "construction.json").read_text()))
    args.output.write_text(json.dumps(result))
    print(len(result["points"]), "vertices,", len(result["facets"]), "facets")
