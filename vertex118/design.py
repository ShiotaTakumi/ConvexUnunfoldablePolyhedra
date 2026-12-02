"""Recover the rounded design by fitting the two weak rims to one strong ear."""
from fractions import Fraction
import json
import sys

import mpmath as mp

from construct import BASE, HERE, RIMS, extended_points, long_weak, map_to_rim
from vectors import add, cross, dot, read_sources, scale, subtract
from design_tools import distance, height_column, norm, real_vector, round_dyadic


def unit(vector):
    return scale(1 / norm(vector), vector)


def rim_parameters(points):
    y, root, s = map(real_vector, points[:3])
    long, short = subtract(y, root), subtract(s, root)
    return norm(short) / norm(long), dot(unit(long), unit(short))


def solve_frame(large, long, short, source_height):
    u, w, inner = map(real_vector, large[1:4])
    height, = real_vector((source_height,))
    azimuth = mp.radians(-104)
    long_ratio, long_cos = rim_parameters(long)
    short_ratio, short_cos = rim_parameters(short)
    relative_scale = long_ratio * short_ratio
    base = distance(w, u)

    def fit(theta, correction):
        # In this chart U is the origin, D=(1,0,0), and X is in the xy plane.
        st = short_ratio * mp.sqrt(1 - short_cos**2)
        t_local = (short_ratio * short_cos, st * mp.cos(theta), st * mp.sin(theta))
        dt = subtract(t_local, (1, 0, 0))
        dx_length = norm(dt) / long_ratio
        dx_angle = mp.atan2(dt[1], dt[0]) + mp.acos(long_cos * norm(dt) / mp.hypot(*dt[:2]))
        x_local = (1 + dx_length * mp.cos(dx_angle), dx_length * mp.sin(dx_angle))
        vx, vy = unit(x_local)

        # Place the chart in the plane of the actual strong ear X,U,inner.
        length = base * (1 + relative_scale * correction)
        x = add(u, (length * mp.cos(azimuth), length * mp.sin(azimuth), height))
        ux = unit(subtract(x, u))
        normal = unit(cross(subtract(u, x), subtract(inner, x)))
        transverse = cross(normal, ux)
        horizontal = add(scale(vx, ux), scale(-vy, transverse))
        vertical = add(scale(vy, ux), scale(vx, transverse))
        chart_scale = distance(x, u) / norm(x_local)
        d = add(u, scale(chart_scale, horizontal))
        shift = scale(chart_scale, add(scale(t_local[0], horizontal),
                                      add(scale(t_local[1], vertical), scale(t_local[2], normal))))
        t = add(u, shift)
        # |XT|^2=|WU|^2 and |WT|^2=|XU|^2 give the half-turn exchanging the rims.
        difference = (length - base) * (length + base) + height**2
        first = (difference - 2 * dot(subtract(x, u), shift) + dot(shift, shift)) / relative_scale
        second = (-difference - 2 * dot(subtract(w, u), shift) + dot(shift, shift)) / relative_scale
        return (first, second), (x, u, w, t, d)

    params = mp.findroot(lambda t, c: fit(t, c)[0], (mp.mpf("-1.5"), mp.mpf(".6")),
                         tol=mp.eps**mp.mpf(".65"))
    _, (x, u, w, t, d) = fit(*params)
    midpoint = scale(mp.mpf(".5"), add(x, w))
    axis = unit(subtract(add(u, t), add(x, w)))
    offset = subtract(d, midpoint)
    e = add(midpoint, subtract(scale(2 * dot(offset, axis), axis), offset))
    return [x, u, w, t, d, e]


def on_plane(point, a, b, c):
    normal = cross(subtract(b, a), subtract(c, a))
    x, y, _ = point
    return x, y, a[2] - (normal[0] * (x - a[0]) + normal[1] * (y - a[1])) / normal[2]


def design(source_height):
    weak, strong = read_sources(BASE)
    large = extended_points(strong, 1, 43)
    long, short = long_weak(weak), extended_points(weak, 1, 11)
    real = solve_frame(large, long, short, source_height)
    frame = [tuple(map(round_dyadic, row)) for row in real]
    frame[0] = frame[0][:2] + (source_height,)
    large[0] = frame[0]
    frame[1:3] = large[1:3]
    center = tuple(sum(axis) / len(frame) for axis in zip(*frame))
    second_rim = [frame[i] for i in RIMS[1]]
    columns = [(Fraction(0), Fraction(0), Fraction(1)), height_column(large, second_rim, center)]
    # Restore exact coplanarity of the two enlarged facets after rounding.
    frame[4] = on_plane(frame[4], frame[0], frame[1], large[3])
    second_inner = map_to_rim(large[3], large, second_rim, columns[1])
    frame[5] = on_plane(frame[5], frame[2], frame[3], second_inner)
    for shape, ring in zip([long, short, long, short], RIMS[2:], strict=True):
        columns.append(height_column(shape, [frame[i] for i in ring], center))
    return dict(frame=[list(map(str, p)) for p in frame],
                height_columns=[list(map(str, p)) for p in columns])


if __name__ == "__main__":
    sys.set_int_max_str_digits(100_000)
    expected = json.loads((HERE / "construction.json").read_text())
    with mp.workprec(4600):
        recomputed = design(Fraction(expected["frame"][0][2]))
    if recomputed != expected:
        raise SystemExit("The regenerated design differs from the rational recipe.")
    print("All six rational frame points and all six height columns match.")
