"""Recompute the frame and affine columns of the 132-vertex construction."""
from fractions import Fraction
import json
import mpmath as mp

from construct import BASE, HERE, RIMS, extended_points
from vectors import add, cross, dot, read_sources, scale, subtract
from design_tools import distance, height_column, norm, real_vector, round_dyadic


def unit(vector):
    return scale(1 / norm(vector), vector)


def design(first):
    weak, strong = read_sources(BASE)
    wide = extended_points(strong, 1, 43)
    wide[0] = (Fraction(first[0]), Fraction(first[1]), Fraction(first[2]) / (1 << 528))
    original = extended_points(strong, 1, 43)
    extension = Fraction(2**96)
    weak_long = extended_points(weak, extension, 11)
    x, u, w = map(real_vector, wide[:3])
    axis = unit(subtract(x, u))
    direction = unit(subtract(w, u))
    transverse = unit(subtract(direction, scale(dot(axis, direction), axis)))
    normal = cross(axis, transverse)
    y, r, s = map(real_vector, weak_long[:3])
    length = distance(x, u) * distance(r, s) / distance(y, r)
    cosine = dot(unit(subtract(y, r)), unit(subtract(s, r)))
    sine = mp.sqrt(1 - cosine*cosine)
    ox, ou, oy, oroot = map(real_vector, original[:4])
    ray, offset = subtract(ox, oroot), subtract(oroot, oy)
    a, b = dot(ray, ray), dot(offset, ray)
    required = distance(w, u) * distance(oy, ou) / length
    stretch = (-b + mp.sqrt(b*b + a*(required*required - dot(offset, offset)))) / a
    far = add(oroot, scale(stretch, ray))
    target = dot(unit(subtract(far, oy)), unit(subtract(ou, oy)))
    # The weak rim fixes a cone around UX. The third strong rim fixes its azimuth.
    azimuth_cosine = (target - cosine*dot(direction, axis)) / (sine*dot(direction, transverse))
    assert -1 < azimuth_cosine < 1
    azimuth_sine = mp.sqrt(1 - azimuth_cosine**2)
    radial = add(scale(azimuth_cosine, transverse), scale(azimuth_sine, normal))
    towards_t = add(scale(cosine, axis), scale(sine, radial))
    point = add(u, scale(length, towards_t))
    frame = [wide[0], wide[1], wide[2], tuple(map(round_dyadic, point))]
    stretch = round_dyadic(stretch)
    shapes = [wide, wide, extended_points(strong, stretch, 43), weak_long]
    center = tuple(sum(axis) / len(frame) for axis in zip(*frame))
    columns = [height_column(shape, [frame[i] for i in rim], center) for shape, rim in zip(shapes, RIMS)]
    return dict(first=list(map(str, first)), weak_extension=str(extension),
                lambdas=["1", "1", str(stretch)],
                frame=[[str(x) for x in point] for point in frame],
                height_columns=[[str(x) for x in column] for column in columns])


if __name__ == "__main__":
    with mp.workprec(4600):
        expected = json.loads((HERE / "construction.json").read_text())
        result = design(list(map(Fraction, expected["first"])))
    if result != expected:
        raise SystemExit("The recomputed design differs from construction.json.")
    print("All frame coordinates, stretch factors and affine columns match the rational recipe.")
