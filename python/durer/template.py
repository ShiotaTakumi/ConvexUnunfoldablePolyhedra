"""Combinatorial and exact geometric data of the template (the 71-vertex cap).

Coordinates are kept as integers on a common scale:
  plane:  x = X / 2^168
  height: h = H / 2^296   (the template roof, zero on the rim, apex r with h = 1)
The cap of the solid at vertical squeeze s is the surface (x, y, -s * h / 2^16).

Edge numbering follows the stacking: the rim edges 0-1, 1-2, 0-2 first, then, recursively from the
rim triangle, the three edges joining a triangle's inserted row to its corners, followed by the
three sub-triangles in order of increasing number of inserted rows (ties in the order
(a,b,r), (b,c,r), (c,a,r)). This keeps the frontier of the ZDD small (at most 10 vertices, against
31 for a breadth-first order and 23 for the decompose order of CountingNonoverlappingUnfoldings).
The same edge ids are used in polyhedron.grh, in the path records and in the edge-set files, so
they must not change once results exist.
"""

from . import source

RIM = (0, 1, 2)


def canonical_cycle(tri):
    """Rotate a triangle (a, b, c) so that its smallest entry comes first (orientation kept)."""
    a, b, c = tri
    k = min(range(3), key=lambda i: tri[i])
    return tri[k:] + tri[:k]


class Template:
    def __init__(self, rows, faces, names=None, birth=None, edge_order=None):
        self.rows = list(rows)            # (X, Y, H) integers
        self.faces = [tuple(f) for f in faces]  # counterclockwise in the plane
        self.names = names
        self.birth = birth                # None for a template that is not a stacked triangulation
        self.edge_order = edge_order      # explicit edge numbering (else the stacking order)
        self.n = len(self.rows)
        self._build_edges()

    # ---- combinatorics -------------------------------------------------------------------------

    def _build_edges(self):
        adj = {v: set() for v in range(self.n)}
        edge_faces = {}
        for fid, (a, b, c) in enumerate(self.faces):
            for u, v in ((a, b), (b, c), (c, a)):
                key = (min(u, v), max(u, v))
                edge_faces.setdefault(key, []).append(fid)
                adj[u].add(v)
                adj[v].add(u)
        self.adjacency = adj

        order = self.edge_order if self.edge_order is not None else self._stacking_edge_order()
        keys = [(min(u, v), max(u, v)) for u, v in order]
        if sorted(keys) != sorted(edge_faces):
            raise ValueError("stacking order does not cover the edges of the faces exactly")
        self.edges = keys                                  # edge_id -> (u, v), u < v
        self.edge_id = {e: i for i, e in enumerate(keys)}  # (u, v) -> edge_id
        self.edge_faces = [edge_faces[e] for e in keys]    # edge_id -> [face ids]
        self.rim_edges = [self.edge_id[(min(u, v), max(u, v))]
                          for u, v in ((0, 1), (1, 2), (0, 2))]

        # Face neighbors in the order of the face's edges (a,b), (b,c), (c,a).
        self.face_neighbors = []
        for fid, (a, b, c) in enumerate(self.faces):
            nb = []
            for u, v in ((a, b), (b, c), (c, a)):
                eid = self.edge_id[(min(u, v), max(u, v))]
                other = [g for g in self.edge_faces[eid] if g != fid]
                nb.append((eid, other[0] if other else None))
            self.face_neighbors.append(nb)

    def _stacking_edge_order(self):
        if self.birth is None:
            raise ValueError("the edge numbering needs the birth triangles")
        child = {canonical_cycle(tri): 3 + k for k, tri in enumerate(self.birth)}

        def size(T):
            r = child.get(canonical_cycle(T))
            if r is None:
                return 0
            a, b, c = T
            return 1 + size((a, b, r)) + size((b, c, r)) + size((c, a, r))

        out = [(0, 1), (1, 2), (0, 2)]

        def walk(T):
            r = child.get(canonical_cycle(T))
            if r is None:
                return
            a, b, c = T
            out.extend([(a, r), (b, r), (c, r)])
            for S in sorted([(a, b, r), (b, c, r), (c, a, r)], key=size):
                walk(S)

        walk((0, 1, 2))
        return out

    def interior_vertices(self):
        return [v for v in range(self.n) if v not in RIM]

    # ---- exact geometry (integers) -------------------------------------------------------------

    def plane_int(self, v):
        """Planar coordinates as integers over 2^168."""
        X, Y, _ = self.rows[v]
        return X, Y

    def cap_point_int(self, v):
        """Cap point at squeeze s = 1 on the scale 2^-312 in all three coordinates:
        (X * 2^144, Y * 2^144, -H), i.e. (x, y, -h / 2^16) times 2^312."""
        X, Y, H = self.rows[v]
        shift = source.H_BITS + source.RELIEF_BITS - source.XY_BITS
        return X << shift, Y << shift, -H


def load(reader="lean"):
    if reader == "lean":
        d = source.read_lean()
        return Template(d["rows"], d["faces"], names=d["names"], birth=d["birth"])
    if reader == "readme":
        d = source.read_readme()
        return Template(d["rows"], d["faces"], birth=d["birth"])
    raise ValueError(reader)


def stacked_faces(birth):
    """Faces of the stacked triangulation: start from (0, 1, 2) and put row 3 + k into the
    counterclockwise triangle birth[k], which must be a face at that time."""
    faces = [(0, 1, 2)]
    index = {canonical_cycle((0, 1, 2)): 0}
    for k, (a, b, c) in enumerate(birth):
        r = 3 + k
        key = canonical_cycle((a, b, c))
        if key not in index:
            raise ValueError(f"birth triangle of row {r} is not a face")
        i = index.pop(key)
        faces[i] = (a, b, r)
        index[canonical_cycle((a, b, r))] = i
        for tri in ((b, c, r), (c, a, r)):
            index[canonical_cycle(tri)] = len(faces)
            faces.append(tri)
    return faces


def make_variant(t, removed):
    """The template with the rows in `removed` taken out (a set closed under the stacking:
    with a row, every row put into one of its triangles). Rows keep their order and are
    renumbered; the faces are rebuilt by stacking. Returns (template, kept original rows)."""
    removed = set(removed)
    if any(v < 3 for v in removed):
        raise ValueError("the rim corners cannot be removed")
    keep = [v for v in range(t.n) if v not in removed]
    idx = {v: i for i, v in enumerate(keep)}
    birth = []
    for k, tri in enumerate(t.birth):
        r = 3 + k
        if r in removed:
            continue
        if any(v in removed for v in tri):
            raise ValueError(f"row {r} lies in a triangle of a removed row; remove it too")
        birth.append(tuple(idx[v] for v in tri))
    rows = [t.rows[v] for v in keep]
    names = [t.names[v] for v in keep] if t.names else None
    return Template(rows, stacked_faces(birth), names=names, birth=birth), keep


def load_json(path):
    """A template written by durer.export_template (template.json), rebuilt and checked against
    the stored faces and edge ids."""
    import json
    from pathlib import Path
    d = json.loads(Path(path).read_text())
    rows = [(int(v["X"], 16), int(v["Y"], 16), int(v["H"], 16)) for v in d["vertices"]]
    faces = [tuple(f["vertices"]) for f in d["faces"]]
    edges = [tuple(e["vertices"]) for e in d["edges"]]
    names = [v["name"] for v in d["vertices"]]
    if d.get("birth") is not None:
        t = Template(rows, faces, names=names, birth=[tuple(b) for b in d["birth"]])
        if edges != t.edges:
            raise ValueError(f"{path}: edge ids differ from the stacking order")
        return t
    return Template(rows, faces, names=names, edge_order=edges)


def remove_vertex_hull(t, v):
    """The template with the interior row v taken out and the hole retriangulated by the lower
    convex hull of the lifted points (x, y, -h): the faces of the new cap over the star of v are
    the triangles of link vertices of v whose plane has every remaining point on or above it.
    The result is generally not a stacked triangulation, so it carries an explicit edge order:
    the old edges keep their order and the new edges take the place of v's first edge.
    Returns (template, kept original rows). The caller must check the result exactly."""
    from itertools import combinations
    if v < 3:
        raise ValueError("the rim corners cannot be removed")
    P = [t.cap_point_int(w) for w in range(t.n)]

    def orient3d(p, q, r, s_):
        a = [q[i] - p[i] for i in range(3)]
        b = [r[i] - p[i] for i in range(3)]
        c = [s_[i] - p[i] for i in range(3)]
        return (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                + a[2] * (b[0] * c[1] - b[1] * c[0]))

    def orient2d(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    link = sorted(t.adjacency[v])
    others = [w for w in range(t.n) if w != v]
    existing = {frozenset(f) for f in t.faces}
    new = []
    for a, b, c in combinations(link, 3):
        if frozenset((a, b, c)) in existing:
            continue  # a face outside the hole that happens to use only link vertices
        if orient2d(P[a], P[b], P[c]) < 0:
            b, c = c, b
        if orient2d(P[a], P[b], P[c]) == 0:
            continue
        # every remaining point on or above the plane (a, b, c): orient3d >= 0 for ccw (a, b, c)
        if all(orient3d(P[a], P[b], P[c], P[w]) >= 0 for w in others if w not in (a, b, c)):
            new.append((a, b, c))
    faces = [f for f in t.faces if v not in f] + new
    keep = others
    idx = {w: i for i, w in enumerate(keep)}
    faces = [tuple(idx[w] for w in f) for f in faces]
    # edge order: old edges in order, new edges at the place of v's first edge
    old_set = {e for e in t.edges if v not in e}
    new_edges = sorted({(min(x, y), max(x, y)) for f in new for x, y in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
                       - old_set)
    order = []
    placed = False
    for e in t.edges:
        if v in e:
            if not placed:
                order.extend(new_edges)
                placed = True
            continue
        order.append(e)
    order = [(idx[x], idx[y]) for x, y in order]
    rows = [t.rows[w] for w in keep]
    names = [t.names[w] for w in keep] if t.names else None
    return Template(rows, faces, names=names, edge_order=order), keep
