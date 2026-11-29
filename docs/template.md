# The template: data and exact checks

This document summarizes how this repository reads the convex cap with 71 vertices and 137 faces (the template) at the center of Barish's counterexample, and what was checked. All checks written here are computations with integers and rational numbers, and are exact (`make check`).

## 1. Where the data come from

The original is in `incoming/barish-02aa6aa/` (the source and the hash are in [incoming/README.md](../incoming/README.md)). Three tables of `FlatDurer/Coordinates.lean` are used.

- `templateTable`: 71 rows `(X, Y, H)` (hexadecimal integers).
- `templateBirth`: for each of the rows 3 to 70, the triangle in which it is placed (3 earlier rows, counterclockwise).
- `templateFaces`: the 137 faces (triples of rows, counterclockwise in the plane).

In this repository the coordinates are read from `incoming/barish-02aa6aa/FlatDurer/Coordinates.lean` only. In the private working repository they were also compared with the tables under "Coordinates" in Barish's README.md, which were read separately, and all three tables agreed completely with Coordinates.lean. His README is not included in this repository. The reading is done by `python/durer/source.py`.

## 2. Conventions of the coordinates

- Plane: `x = X / 2^168`, `y = Y / 2^168`. The rim is the triangle X = (0,0), U = (1,0), Y = (0,1) (rows 0, 1, 2).
- Height: `h = H / 2^296`. It is 0 on the rim and has its maximum `h = 1` at the vertex r (row 3).
- The cap under the face ABD of the solid is `(x, y, -h / 2^16)`. With the vertical squeeze s it becomes `(x, y, -s·h / 2^16)`. Even at s = 1 the depth is only `2^-16`.
- The search tools handle only s = 2^-K (K an integer, K ≥ 0). The number of bits of the mantissas of the coordinates does not change with s, so the coordinates can be held exactly even when K is large.

## 3. Vertices, faces, edges, and the edge numbering

The template is a stacked triangulation. Starting from the triangle of rows 0, 1, 2, the rows 3 to 70 are placed one by one inside a face, and that face is split into three. All faces are triangles, and there are 207 edges (the 3 rim edges and 204 interior edges).

The edge numbering is decided by `python/durer/template.py`, and all files of `data/template/` and the results use this numbering.

- Rim edges: 0-1 → 0, 1-2 → 1, 0-2 → 2.
- Then the tree of the stacking is traversed from the rim triangle. The 3 edges that join the row placed in a triangle to its 3 corners are listed, and the sub-triangle with fewer placed rows is visited first.
- With this order, the frontier of the ZDD has at most 10 vertices. With the breadth-first order it is 31, and with the order of Phase 1 (decompose) of CountingNonoverlappingUnfoldings it is 23. With the breadth-first order the ZDD exceeded 6 GB and did not finish.

What `make data` (`python -m durer.export_template`) writes:

| File | Contents |
|---|---|
| `template.json` | Vertices (hexadecimal numerators and names), faces and their adjacent faces, edges and their numbers |
| `mesh.txt` | The same, in a flat form that the C++ search tools read |
| `polyhedron.grh` | The graph for TdZdd. Line i is edge i (`u v`, row numbers) |
| `forced_rim.jsonl` | 2 lines that force the rim edges 0-1 and 0-2 to be cut (Section 5) |

## 4. Exact checks (`python -m durer.check_template`)

The results are in `output/template/checks.txt`.

1. The tables of Coordinates.lean and of README.md agree in the 71 rows, the 68 triangles and the 137 faces. (This comparison was made in the private working repository. It is not run in this repository, because Barish's README is not included here.)
2. V, F, E = 71, 137, 207, and V − E + F = 1 (a disk). Each of the 3 rim edges belongs to 1 face, and each of the other 204 edges belongs to 2 faces. The faces are consistently oriented (each directed edge occurs once). Every interior vertex has degree at least 3.
3. Each of the rows 3 to 70 lies strictly inside a triangle that is a face at the time the row is placed. Following these subdivisions in order gives exactly the same 137 faces as the table of faces (with the same orientation).
4. Every face is counterclockwise in the plane, and the sum of the areas equals the area of the rim triangle (the faces tile it with no gap and no overlap). The 71 points are all distinct.
5. The height is 0 at the 3 corners of the rim and positive at the 68 interior vertices.
6. The cap is strictly convex across every one of the 204 interior edges (the orientation determinant of the two adjacent faces is positive; no two adjacent faces lie in the same plane). This determinant is linear in the column of heights, so its sign is the same for every s > 0.
7. On every face `|∇h| ≤ 5` (the maximum is 4.5805). That is, the face normals are within `arctan(5·2^-16·s)` of the axis.

Numbers found along the way (computed from the exact values):

- The smallest distance in the plane between two vertices, and the shortest edge: both `2^-115.16`.
- The smallest area: `2^-282.13` (there are very thin faces).

## 5. Rim-rooted forests and spanning trees

When the cap is cut along edges and opened, if this cap is connected through its own edges only in the net of the solid, then the edges cut in the interior form a forest, and every component contains exactly one rim vertex (the "forest rooted on the rim" of Barish's README). Such forests correspond one to one to the spanning trees of the graph in which the 3 rim vertices are contracted to one point. The interior edges that stay glued form a spanning tree of the adjacency graph of the 137 faces.

Contracting the rim creates parallel edges (for example, r is joined to all 3 corners). So the rim is not contracted: the graph G with 71 vertices and 207 edges is passed to the ZDD as it is, and the rim edges 0-1 and 0-2 are required to be "always cut". The spanning trees of G that contain 0-1 and 0-2 correspond one to one to the spanning trees of the contracted graph (the third rim edge would close a cycle, so it is not in the tree). The ZDD binary removes the trees in which none of the edges of a line `{"edges": [...]}` is cut, so a line with a single edge `{"edges": [e]}` forces e to be cut.

The number was counted in two ways, and the two counts agree (`python -m durer.count_trees`; the result is in `output/template/spanning_trees.json`; exact).

| Method | Number of rim-rooted forests |
|---|---|
| Matrix-tree theorem (the determinant of the Laplacian restricted to the 68 interior vertices; in integers, by the Bareiss method) | 450781154655071015184042386828186604506624 |
| ZDD (Phase 4 of Counting, with the 2 rim edges forced) | 450781154655071015184042386828186604506624 |

This is about 4.5 × 10^41. For reference, G has 12294754097747336007316464965972204926710196 spanning trees when the rim edges are not forced.

## 6. Angle deficits (a check of the unfolding computation)

`mope_search --check-fans` compares, at each of the 68 interior vertices, the rotation angle obtained by unfolding the faces around the vertex once around, with the angle deficit `2π − Σ angles` computed separately from the sum of the face angles. `make check` checks the following at s = 1 with 1024 bits.

- The angle deficit is positive at all 68 vertices (another check of convexity).
- The difference between the rotation angle and the angle deficit is smaller than half of the precision. The actual value is, in relative terms, 2^-698 at worst. With 2048 bits it is 2^-1723.

At s = 1 the largest angle deficit is `2^-28.13`, at r, and the smallest is `2^-323.30`. At s = 2^-K the deficits become smaller in proportion to s² (for K = 8, 16, 32 it was checked that the exponent goes down by exactly 2K; numerical).
