"""Recover the five frame vertices and all affine columns from the two cap templates."""
from fractions import Fraction
import json
import mpmath as mp

from construct import BASE, HERE, RIMS, add, cross, dot, extended_points, read_sources, scale, subtract
from design_tools import distance, height_column, norm, real_vector, round_dyadic


def unit(vector):
    return scale(1 / norm(vector), vector)


def weak_shape(points):
    y, r, s = map(real_vector, points[:3])
    ry, rs = subtract(y, r), subtract(s, r)
    return norm(rs) / norm(ry), dot(unit(ry), unit(rs))


def design():
    weak, strong = read_sources(BASE)
    long_factor = Fraction(200)
    weak_factor = Fraction(2**96)
    long_cap = extended_points(strong, long_factor, 43)
    original = extended_points(strong, 1, 43)
    weak_long = extended_points(weak, weak_factor, 11)
    weak_short = extended_points(weak, 1, 11)
    x, u, w, r = map(real_vector, long_cap[:4])
    unit_ux = unit(subtract(x, u))
    normal = unit(cross(subtract(u, x), subtract(r, x)))
    transverse = cross(normal, unit_ux)
    eps1, cos1 = weak_shape(weak_long)
    eps2, cos2 = weak_shape(weak_short)
    original_x, original_u, original_y, original_r = map(real_vector, original[:4])
    ray = subtract(original_x, original_r)
    offset = subtract(original_r, original_y)
    a, b = dot(ray, ray), dot(offset, ray)
    old_base = distance(original_y, original_u)

    def fit(theta):
        # Work temporarily with U=(0,0,0), D=(1,0,0), and X in the xy plane.
        height = eps2 * mp.sqrt(1 - cos2**2)
        t = (eps2 * cos2, height * mp.cos(theta), height * mp.sin(theta))
        dt = subtract(t, (1, 0, 0))
        xd = norm(dt) / eps1
        direction = mp.atan2(dt[1], dt[0]) + mp.acos(cos1 * norm(dt) / mp.hypot(*dt[:2]))
        flat_x = (1 + xd * mp.cos(direction), xd * mp.sin(direction))
        vx, vy = unit(flat_x)
        axis_d = add(scale(vx, unit_ux), scale(-vy, transverse))
        axis_y = add(scale(vy, unit_ux), scale(vx, transverse))
        factor = distance(x, u) / norm(flat_x)
        point_d = add(u, scale(factor, axis_d))
        point_t = add(u, scale(factor, add(scale(t[2], normal),
                            add(scale(t[0], axis_d), scale(t[1], axis_y)))))
        # W, T, U must match the three sides of the last large cap.
        base = distance(point_t, u)
        target = distance(w, u) * old_base / base
        stretch = (-b + mp.sqrt(b*b + a*(target**2 - dot(offset, offset)))) / a
        far = add(original_r, scale(stretch, ray))
        difference = distance(far, original_u) / old_base - distance(w, point_t) / base
        return point_d, point_t, stretch, difference

    theta = mp.findroot(lambda ang: fit(ang)[3], (-mp.mpf(".08"), -mp.mpf(".38")))
    point_d, point_t, stretch, _ = fit(theta)
    d = list(map(round_dyadic, point_d))
    # Solve for D's third coordinate exactly to make X,D,U,r coplanar.
    xq, uq, _, rq = long_cap[:4]
    n = cross(subtract(uq, xq), subtract(rq, xq))
    d[2] = xq[2] - (n[0]*(d[0] - xq[0]) + n[1]*(d[1] - xq[1])) / n[2]
    frame = [*long_cap[:3], tuple(d), tuple(map(round_dyadic, point_t))]
    stretch = round_dyadic(stretch)
    narrow = extended_points(strong, stretch, 43)
    center = tuple(sum(axis) / len(frame) for axis in zip(*frame))
    columns = [(Fraction(0), Fraction(0), Fraction(1))]
    for source, rim in zip((long_cap, narrow, weak_long, weak_short), RIMS[1:], strict=True):
        columns.append(height_column(source, [frame[i] for i in rim], center))
    return dict(frame=[[str(x) for x in p] for p in frame],
                height_columns=[[str(x) for x in v] for v in columns],
                lambdas=list(map(str, (long_factor, long_factor, stretch))),
                weak_extension=str(weak_factor))


if __name__ == "__main__":
    with mp.workprec(4600):
        result = design()
    if result != json.loads((HERE / "construction.json").read_text()):
        raise SystemExit("The recomputed design differs from construction.json.")
    print("All frame coordinates, stretch factors and affine columns match the rational recipe.")
