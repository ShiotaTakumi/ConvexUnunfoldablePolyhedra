"""Check a polygonal cap and its finite guard-path cover."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tree_cover import tree_cover
from develop import Develop, cross, dot, incidence, sub, tree_count


def check_support(points, faces, rim, cap_count):
    assert len(set(points)) == len(points)
    assert len(set(p[:2] for p in points)) == len(points)
    assert len(set(map(frozenset, faces))) == len(faces)
    assert set().union(*map(set, faces)) == set(range(len(points)))
    supports = 0
    for face in faces:
        assert len(face) >= 3 and len(set(face)) == len(face)
        a, b, c = (points[v] for v in face[:3])
        n = cross(sub(b, a), sub(c, a))
        assert n[2] > 0
        for v, p in enumerate(points):
            h = dot(n, sub(p, a))
            if v in face:
                assert h == 0
            else:
                assert h < 0, (face, v)
                supports += 1
        for u, v in zip(face, face[1:] + face[:1]):
            assert all(cross(sub(points[v], points[u]), sub(points[w], points[u]))[2] > 0
                       for w in face if w not in (u, v))
    a, b, c = rim
    rim_edges = {(a, b), (b, c), (c, a)}
    apex = len(points) - 1
    assert faces[-1] == (b, a, apex)
    assert all(apex not in face for face in faces[:cap_count])
    for i in set(range(apex)) - set(rim):
        for u, v in rim_edges:
            assert cross(sub(points[v], points[u]), sub(points[i], points[u]))[2] > 0
    boundary = set()
    disk = incidence(faces[:cap_count])
    for rows in disk.values():
        if len(rows) == 1:
            boundary.add(rows[0][1:])
        else:
            assert len(rows) == 2 and rows[0][1:] == rows[1][1:][::-1]
    assert boundary == rim_edges and apex - len(disk) + cap_count == 1
    return supports, len(disk)


def fan_triangulation(faces):
    true_edges = set(incidence(faces))
    triangles = []
    original = []
    for i, face in enumerate(faces):
        for j in range(1, len(face) - 1):
            triangles.append((face[0], face[j], face[j + 1]))
            original.append(i)
    real_dual = []
    glue = {}
    auxiliaries = []
    for edge, rows in incidence(triangles).items():
        if len(rows) == 1:
            assert edge in true_edges
            continue
        assert len(rows) == 2 and rows[0][1:] == rows[1][1:][::-1]
        i, j = (r[0] for r in rows)
        a, b = original[i], original[j]
        if edge in true_edges:
            assert a != b
            real_dual.append((min(a, b), max(a, b)))
            glue[i, j] = glue[j, i] = len(real_dual) - 1
        else:
            assert a == b
            auxiliaries.append(edge)
            glue[i, j] = glue[j, i] = None
    assert len(auxiliaries) == len(triangles) - len(faces)
    assert len(set(real_dual)) == len(real_dual)
    return triangles, real_dual, glue, auxiliaries


def certified_paths(paths, dev, glue, guard, center, scale):
    exclusions = set()
    minimum = None
    unresolved = 0
    guard_paths = 0
    for path in paths:
        a, b = path[0], path[-1]
        first, last = dev.ends(path)
        if a == guard:
            first = dev.shrink(first, center, scale)
        if b == guard:
            last = dev.shrink(last, center, scale)
        guard_paths += guard in (a, b)
        margin = dev.overlap(a, b, first, last)
        if not margin:
            unresolved += 1
            continue
        minimum = margin if minimum is None else min(minimum, margin)
        constraint = 0
        for u, v in zip(path, path[1:]):
            edge = glue[u, v]
            if edge is not None:
                constraint |= 1 << edge
        exclusions.add(constraint)
    minimal = []
    for mask in sorted(exclusions, key=lambda v: (v.bit_count(), v)):
        if not any(mask & subset == subset for subset in minimal):
            minimal.append(mask)
    return minimal, unresolved, guard_paths, minimum


def check(path, shrink_power, bits):
    raw = json.loads(path.read_text())
    names = raw['names']
    points = [tuple(map(Fraction, row)) for row in raw['points']]
    assert len(set(names)) == len(names) == len(points)
    apex = len(points) - 1
    assert all(0 <= v <= apex for face in raw['faces'] + [raw['guard']] for v in face)
    faces = list(map(tuple, raw['faces'])) + [tuple(raw['guard'])]
    rim = tuple(names.index(v) for v in ('Y', 'r', 's'))
    supports, cap_ridges = check_support(points, faces, rim, len(faces) - 1)
    triangle, dual, glue, auxiliaries = fan_triangulation(faces)
    paths = list(map(tuple, raw['evidence']))
    assert len(paths) == len({min(p, p[::-1]) for p in paths})
    assert all(0 <= f < len(triangle) for p in paths for f in p)
    scale = Fraction(2)**-528
    dev = Develop([(x, y, scale*z) for x, y, z in points], triangle, bits)
    minimal, unresolved, guards, margin = certified_paths(paths, dev, glue, len(triangle)-1, rim[1], Fraction(2)**-shrink_power)
    if unresolved:
        raise ValueError(f'{path.name}: {unresolved}/{len(paths)} unresolved overlap paths')
    total, survivors, states, _ = tree_cover(len(faces), dual, minimal)
    assert total == tree_count(len(faces), dual)
    compact = {v: i + 1 for i, v in enumerate(sorted(set(range(apex)) - set(rim)))}
    cap_edges = incidence(faces[:-1])
    contracted = [(compact.get(u, 0), compact.get(v, 0)) for u, v in cap_edges
                  if u in compact or v in compact]
    assert total == tree_count(len(compact) + 1, contracted)
    assert survivors == 0
    triangle_dual = sorted((i, j) for i, j in glue if i < j)
    return dict(case=path.stem, cap_vertices=apex, cap_ridges=cap_ridges,
                cap_face_sizes=dict(sorted(Counter(map(len, faces[:-1])).items())), aux=len(auxiliaries),
                support_tests=supports, paths=len(paths), guard_paths=guards,
                normalized_margin_log2=margin.bit_length() - 1 - bits,
                true_total=total, triangle_total=tree_count(len(triangle), triangle_dual),
                survivors=survivors, minimal=len(minimal), frontier_states=states)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    # vertex101/ holds no template in this format; name the case files explicitly.
    parser.add_argument('cases', nargs='+', type=Path)
    parser.add_argument('--shrink-power', type=int, default=896)
    parser.add_argument('--bits', type=int, default=4096)
    args = parser.parse_args()
    assert args.shrink_power >= 0 and args.bits > 0
    cases = args.cases
    assert cases
    for path in cases:
        print(json.dumps(check(path, args.shrink_power, args.bits)), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    main()
