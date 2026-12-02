"""Real-number helpers for recomputing the rounded frame (not part of the argument)."""
from fractions import Fraction

import mpmath as mp

from vectors import add, cross, dot, scale, subtract

ROUND_BITS = 4096


def real_vector(vector):
    return tuple(mp.mpf(value.numerator) / value.denominator for value in vector)


def norm(vector):
    return mp.sqrt(dot(vector, vector))


def distance(a, b):
    return norm(subtract(a, b))


def round_dyadic(value):
    denominator = 1 << ROUND_BITS
    return Fraction(int(mp.nint(value * denominator)), denominator)


def height_column(source, rim, interior):
    """Map the source vertical direction by its tangent and outward normal parts."""
    a, b, c = source[:3]
    u, v = subtract(b, a), subtract(c, a)
    world_a, world_b, world_c = rim
    world_u, world_v = subtract(world_b, world_a), subtract(world_c, world_a)

    local_normal = cross(u, v)
    world_normal = cross(world_u, world_v)
    local_unit = real_vector(local_normal)
    world_unit = real_vector(world_normal)
    local_unit = scale(1 / norm(local_unit), local_unit)
    world_unit = scale(1 / norm(world_unit), world_unit)
    edge_scale = norm(real_vector(world_u)) / norm(real_vector(u))

    uu, uv, vv = dot(u, u), dot(u, v), dot(v, v)
    gram_det = uu * vv - uv**2
    along_u = (u[2] * vv - v[2] * uv) / gram_det
    along_v = (v[2] * uu - u[2] * uv) / gram_det
    tangent = add(scale(along_u, world_u), scale(along_v, world_v))

    interior_side = dot(world_normal, subtract(interior, world_a))
    cap_side = dot(local_normal, subtract(source[3], a))
    sign = 1 if interior_side * cap_side < 0 else -1
    normal = scale(sign * edge_scale * local_unit[2], world_unit)
    return tuple(map(round_dyadic, add(real_vector(tangent), normal)))

