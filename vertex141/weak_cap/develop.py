"""Verify the rational patch, finite overlaps, and spanning-tree cover."""
from collections import defaultdict
from fractions import Fraction
from math import isqrt
from pathlib import Path
import argparse
import json

from tree_cover import tree_cover


class Dyadic:
    def __init__(self, bits):
        self.bits = bits
        self.unit = 1 << bits
        self.zero = (0, 0)
        self.one = (self.unit, self.unit)

    def interval(self, value):
        scaled = value.numerator << self.bits
        denominator = value.denominator
        return scaled // denominator, -(-scaled // denominator)

    def sqrt(self, value):
        scaled = value.numerator << (2 * self.bits)
        denominator = value.denominator
        lower = isqrt(scaled // denominator)
        return lower, lower + (lower * lower * denominator != scaled)

    @staticmethod
    def add(a, b):
        return a[0] + b[0], a[1] + b[1]

    @staticmethod
    def sub(a, b):
        return a[0] - b[1], a[1] - b[0]

    def mul(self, a, b):
        values = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
        return min(values) >> self.bits, -(-max(values) >> self.bits)

    def add_point(self, a, b):
        return self.add(a[0], b[0]), self.add(a[1], b[1])

    def sub_point(self, a, b):
        return self.sub(a[0], b[0]), self.sub(a[1], b[1])

    def mul_point(self, a, b):
        x, y = a
        u, v = b
        return self.sub(self.mul(x, u), self.mul(y, v)), self.add(self.mul(x, v), self.mul(y, u))

    def scale_point(self, p, scale):
        return tuple(self.mul(x, scale) for x in p)

    def cross(self, a, b):
        return self.sub(self.mul(a[0], b[1]), self.mul(a[1], b[0]))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def doubled_area(a, b, c):
    return cross(sub(b, a), sub(c, a))[2]


def incidence(faces):
    edge_faces = defaultdict(list)
    for i, face in enumerate(faces):
        for a, b in zip(face, face[1:] + face[:1]):
            edge_faces[tuple(sorted((a, b)))].append((i, a, b))
    return edge_faces


def check_support(points, faces, rim, apex):
    assert len(points) == len(set(points)) and len(set(p[:2] for p in points)) == len(points)
    assert len(faces) == len({frozenset(face) for face in faces})
    assert set().union(*map(set, faces)) == set(range(len(points)))
    supports = 0
    for face in faces:
        assert len(face) == len(set(face)) == 3
        a, b, c = (points[v] for v in face)
        normal = cross(sub(b, a), sub(c, a))
        assert normal[2] > 0
        for v, point in enumerate(points):
            if v not in face:
                assert dot(normal, sub(point, a)) < 0, (face, v)
                supports += 1
    a, b, c = rim
    assert set(faces[-1]) == {a, b, apex}
    assert all(apex not in face for face in faces[:-1])
    for i, point in enumerate(points):
        if i not in {*rim, apex}:
            assert all(doubled_area(points[u], points[v], point) > 0 for u, v in ((a, b), (b, c), (c, a)))
    boundary_edges = set()
    disk_incidence = incidence(faces[:-1])
    for rows in disk_incidence.values():
        if len(rows) == 1:
            boundary_edges.add(rows[0][1:])
        else:
            assert len(rows) == 2 and rows[0][1:] == rows[1][1:][::-1]
    assert boundary_edges == {(a, b), (b, c), (c, a)}
    assert len(points) - 1 - len(disk_incidence) + len(faces) - 1 == 1
    return supports


class Develop:
    def __init__(self, points, faces, bits):
        self.faces = faces
        self.calc = calc = Dyadic(bits)
        self.ratios = []
        for face in faces:
            ratios = {}
            for i, a in enumerate(face):
                for j, b in enumerate(face):
                    if i == j:
                        continue
                    c = next(v for v in face if v not in (a, b))
                    u, v = sub(points[b], points[a]), sub(points[c], points[a])
                    length_sq = dot(u, u)
                    normal = cross(u, v)
                    height = calc.sqrt(dot(normal, normal) / length_sq**2)
                    if (j - i) % 3 == 2:
                        height = calc.sub(calc.zero, height)
                    ratios[a, b] = (c, (calc.interval(dot(u, v) / length_sq), height))
            self.ratios.append(ratios)
        self.hinges = {}
        for edge, rows in incidence(faces).items():
            if len(rows) == 2:
                (i, a, b), (j, c, d) = rows
                assert (a, b) == (d, c)
                self.hinges[i, j] = self.hinges[j, i] = edge

    def next_triangle(self, face, edge, a, b):
        calc = self.calc
        v, ratio = self.ratios[face][edge]
        c = calc.add_point(a, calc.mul_point(calc.sub_point(b, a), ratio))
        return {edge[0]: a, edge[1]: b, v: c}

    def ends(self, path):
        assert len(path) >= 2 and len(set(path)) == len(path)
        f = path[0]
        a, b, _ = self.faces[f]
        calc = self.calc
        root = self.next_triangle(f, (a, b), (calc.zero, calc.zero), (calc.one, calc.zero))
        current = root
        for f, g in zip(path, path[1:]):
            a, b = self.hinges[f, g]
            current = self.next_triangle(g, (a, b), current[a], current[b])
        return root, current

    def shrink(self, triangle, center, scale):
        calc = self.calc
        origin = triangle[center]
        scale = calc.interval(scale)
        return {v: calc.add_point(origin, calc.scale_point(calc.sub_point(point, origin), scale))
                if v != center else origin for v, point in triangle.items()}

    def overlap(self, i, j, first, last):
        calc = self.calc
        first = [first[v] for v in self.faces[i]]
        last = [last[v] for v in self.faces[j]]
        margins = []
        for a, b in ((first, last), (last, first)):
            for u, v in zip(a, a[1:] + a[:1]):
                edge = calc.sub_point(v, u)
                margin = max(calc.cross(edge, calc.sub_point(w, u))[0] for w in b)
                if margin <= 0:
                    return 0
                margins.append(margin)
        return min(margins)


def load(path):
    data = json.loads(path.read_text())
    names, faces = data['names'], list(map(tuple, data['faces']))
    assert len(set(names)) == len(names)
    assert all(0 <= v < len(names) for face in faces for v in face)
    points = [tuple(map(Fraction, row)) for row in data['points']]
    assert len(names) == len(points) and all(len(p) == 3 for p in points)
    paths = list(map(tuple, data['paths']))
    assert len(paths) == len({min(path, path[::-1]) for path in paths})
    assert all(0 <= f < len(faces) for path in paths for f in path)
    return data, faces, points, paths


def check_paths(data, faces, points, paths, bits, shrink_power):
    scale = Fraction(2) ** data['squeeze_exponent']
    finite = [(x, y, z * scale) for x, y, z in points]
    geometry = Develop(finite, faces, bits)
    size = Fraction(2) ** (-shrink_power)
    center = data['names'].index('r')
    guard = len(faces) - 1
    verified, uncertain = [], []
    minimum = None
    for path in paths:
        first, last = geometry.ends(path)
        if shrink_power:
            if path[-1] == guard:
                last = geometry.shrink(last, center, size)
            if path[0] == guard:
                first = geometry.shrink(first, center, size)
        margin = geometry.overlap(path[0], path[-1], first, last)
        if margin:
            verified.append(path)
            minimum = margin if minimum is None else min(minimum, margin)
        else:
            uncertain.append(path)
    return verified, uncertain, minimum.bit_length() - 1 - bits if minimum else None


def determinant(matrix):
    previous = 1
    for k in range(len(matrix) - 1):
        pivot = matrix[k][k]
        assert pivot > 0
        for i in range(k + 1, len(matrix)):
            for j in range(k + 1, len(matrix)):
                value = matrix[i][j] * pivot - matrix[i][k] * matrix[k][j]
                matrix[i][j], remainder = divmod(value, previous)
                assert remainder == 0
            matrix[i][k] = 0
        previous = pivot
    return matrix[-1][-1]


def tree_count(n, edges):
    minor = [[0] * (n - 1) for _ in range(n - 1)]
    for u, v in edges:
        for a, b in ((u, v), (v, u)):
            if a != n - 1:
                minor[a][a] += 1
                if b != n - 1:
                    minor[a][b] -= 1
    return determinant(minor)


def path_constraints(faces, paths):
    edges = sorted((rows[0][0], rows[1][0]) for rows in incidence(faces).values() if len(rows) == 2)
    edge_idx = {e: i for i, e in enumerate(edges)}
    forbidden = set()
    for path in paths:
        mask = 0
        for u, v in zip(path, path[1:]):
            mask |= 1 << edge_idx[tuple(sorted((u, v)))]
        forbidden.add(mask)
    essential = []
    for mask in sorted(forbidden, key=lambda mask: (mask.bit_count(), mask)):
        if not any(mask & shorter == shorter for shorter in essential):
            essential.append(mask)
    return edges, essential


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('patch', nargs='?', type=Path, default=Path(__file__).with_name('patch.json'))
    parser.add_argument('--bits', type=int, default=3072)
    parser.add_argument('--shrink-power', type=int, default=0)
    parser.add_argument('--cover-input', type=Path, help='Write checked clauses for the optional C++ check')
    args = parser.parse_args()
    assert args.bits > 0 and args.shrink_power >= 0
    data, faces, points, paths = load(args.patch)
    assert data['squeeze_exponent'] < 0
    print('Strict supporting half-space tests:', check_support(points, faces, data['boundary'], data['guard_apex']), flush=True)
    verified, uncertain, margin_exp = check_paths(data, faces, points, paths, args.bits, args.shrink_power)
    if uncertain:
        raise SystemExit(f'Unable to certify {len(uncertain)} input paths.')
    print('Finite overlap paths:', len(verified), '(normalized margin >= 2^%d)' % margin_exp, flush=True)
    edges, forbidden = path_constraints(faces, verified)
    print('Dual faces and edges:', len(faces), len(edges), flush=True)
    matrix_count = tree_count(len(faces), edges)
    total, survivors, states, nodes = tree_cover(len(faces), edges, forbidden)
    assert total == matrix_count
    print('Total spanning trees:', total, flush=True)
    print('Inclusion-minimal forbidden paths:', len(forbidden), flush=True)
    print('Spanning tree frontier states and decision diagram nodes:', states, nodes, flush=True)
    print('Surviving spanning trees:', survivors, flush=True)
    if survivors:
        raise SystemExit(1)
    if args.cover_input:
        rows = [f'{len(faces)} {len(edges)} {len(forbidden)}']
        rows.extend(f'{a} {b}' for a, b in edges)
        rows.extend(map(str, forbidden))
        args.cover_input.write_text('\n'.join(rows) + '\n')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    main()
