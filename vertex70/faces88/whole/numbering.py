"""The numbering of the edges of the triangulated solid that the list of paths uses.

paths.jsonl.gz was written by a search program of the private working repository; it names an edge by its
position in the list that edge_list gives for the solid divided into its 136 triangles (204 edges, 48 of them flat).
The functions below are copied unchanged from that repository (tools/below101/whole/whole.py).
"""


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def orient(points, faces):
    centre = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    out = []
    for f in faces:
        a, b, c = (points[v] for v in f)
        s = dot(cross(sub(b, a), sub(c, a)), sub(centre, a))
        assert s != 0
        out.append(tuple(f) if s < 0 else (f[0], f[2], f[1]))
    return out


def edge_list(points, faces, order=None):
    """Edges for the spanning tree ZDD: vertices in the given order (default: as numbered, i.e. the frame and then cell
    by cell), edges by (later end, earlier end).  A greedy "fewest open neighbors" order was tried and made the ZDD of
    the 70-vertex solid much larger, so the plain order is kept."""
    order = list(range(len(points))) if order is None else order
    rank = {v: i for i, v in enumerate(order)}
    keys = {tuple(sorted((f[k], f[(k + 1) % 3]))) for f in faces for k in range(3)}
    return sorted(keys, key=lambda e: (max(rank[e[0]], rank[e[1]]), min(rank[e[0]], rank[e[1]])))
