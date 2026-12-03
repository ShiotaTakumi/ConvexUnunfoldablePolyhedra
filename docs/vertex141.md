# A convex polyhedron with 141 vertices and no net

This page describes the third solid of the repository, a convex polyhedron with 141 vertices and rational coordinates for which every edge unfolding overlaps; its files are in [`vertex141/`](../vertex141/), and the other two solids are described in the [README](../README.md) and in [`proof.md`](proof.md).

> [!IMPORTANT]
> **Status: proof draft.** All computer checks pass. The lemmas that connect the checks to the claim have not been checked by a person (section 8). The claim is made for one solid only.

## 1. Edge unfoldings and overlap

The claim of section 2 is about edge unfoldings of one convex polyhedron. The edges of the polyhedron are called *true edges*, to distinguish them from auxiliary edges used only in computation (section 5).

> **Definition (edge unfolding).** An *edge unfolding* of a convex polyhedron $P$ is obtained by cutting the surface of $P$ along some of its true edges (the *cut edges*), so that the faces of $P$ stay connected through the true edges not cut (the *glued edges*), and laying all faces of $P$ in the plane so that each glued edge has its two faces on opposite sides.

> **Definition (overlap).** An edge unfolding *overlaps* if two distinct faces have intersecting open interiors.

Contact of two faces along edges or at points does not count as an overlap. A polyhedron has a *net* if some edge unfolding of it does not overlap.

## 2. The claim

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates and 141 vertices such that every edge unfolding of it overlaps.

The claim is made for one solid, built in section 3. Its construction contains a *height factor* (section 3.4), which scales the heights of the caps and is fixed at $2^{-528}$; nothing is claimed for other values of the height factor.

Data of the solid:

- 141 vertices, all of them extreme points;
- 408 true edges;
- 269 faces: 260 triangles and 9 quadrilaterals;
- Euler's formula: $141 - 408 + 269 = 2$;
- all coordinates rational.

Comparison with the solids of the README. There, $s$ is the vertical squeeze factor of the solid; the 141-vertex solid has no such parameter and instead has the one fixed height factor.

| | Barish's solid | 168-vertex candidate | 141-vertex solid |
|---|---|---|---|
| Vertices | 276 | 168 | 141 |
| Shape | tetrahedron with four equal caps | tetrahedron with four equal caps | five caps of two kinds on a frame of five vertices (section 3) |
| Faces | triangles | triangles | triangles and quadrilaterals |
| Range of the claim | every $0 < s \le 2^{-128}$ | every $0 < s \le 2^{-128}$ | the single height factor $2^{-528}$ |

## 3. Construction

### 3.1 Frame and caps

The solid is assembled from five pieces of surface, the caps, placed on five points, the frame.

- The *frame* consists of the five points $X, U, W, D, T$ of the solid.
- A *cap* is a disk made of faces of the solid. The boundary of a cap is its *rim*. The vertices of a cap not on its rim are its *interior vertices*, and the edges of a cap not on its rim are its *interior edges*.
- The surface of the solid is divided into five caps, numbered 0 to 4. Two caps meet only along *seams*: the eight true edges $XD, DU, UW, WX, XT, TW, TU, DT$ of the solid. Each seam lies between two different caps.

A *template* is the coordinates of a cap before it is placed in the solid. Caps are of two kinds, *strong* and *weak*, and the caps of each kind are placed copies of one template (strong: below; weak: section 3.3). The two kinds differ in when they force an overlap (section 4.2): a strong cap whenever it unfolds in one piece, a weak cap when in addition its designated edge is glued. In the table, the rim of each cap is given as a cycle along its edges, and the count of interior vertices excludes the rim vertices. The designated edge of a weak cap is defined in section 3.3.

| Cap | Kind | Rim | Interior vertices | Faces | Designated edge |
|---|---|---|---|---|---|
| 0 | strong | $X D U W$ | 40 | 81 | |
| 1 | strong | $X T W$ | 40 | 81 | |
| 2 | strong | $W T U$ | 40 | 81 | |
| 3 | weak | $X D T$ | 8 | 13 | $XD$ |
| 4 | weak | $D U T$ | 8 | 13 | $DU$ |

Vertex count: $5 + 3 \cdot 40 + 2 \cdot 8 = 141$.

**Strong-cap template.** The strong-cap template is a disk with 43 vertices (the rim vertices $x, u, y$ and 40 interior vertices), 81 triangles, and 123 edges, of which 120 are interior. The rim vertex $x$ lies on exactly two triangles of the template, and they share one interior vertex, written $r$: the triangles are $x u r$ and $y x r$, and both contain the edge $x r$.

Before placement, $x$ is replaced, in the coordinates of the template, by $r + \lambda (x - r)$, where $\lambda$ is the *stretch factor* of the strong cap. This changes only the two triangles at $x$. The stretch factors are design parameters that let the caps fit the frame (section 3.5); the overlap checks undo the stretch (section 5.1). After stretching, the rim $(x, u, y)$ is sent to

- $(X, U, W)$ for cap 0, with $\lambda = 200$;
- $(X, T, W)$ for cap 1, with $\lambda = 200$;
- $(W, T, U)$ for cap 2, with $\lambda \approx 4.31334 \times 10^{35}$.

The image of $r$ in strong cap $i$ is written $r_i$.

### 3.2 The quadrilateral face

Cap 0 has four rim vertices because it carries one quadrilateral face. The point $D$ is placed in the plane of the triangle $X U r_0$, the image of $x u r$ in cap 0. In the solid, this triangle is replaced by the convex quadrilateral face $X D U r_0$. So the rim of cap 0 has the two edges $XD$ and $DU$ instead of $XU$, and $D$ lies on no interior edge of cap 0: its only face in cap 0 is the quadrilateral, whose edges at $D$ are $XD$ and $DU$. Apart from this one face, cap 0 has the faces of the stretched template.

### 3.3 Weak caps, designated edges and guards

**Weak-cap template.** The weak-cap template is a disk with 11 vertices (three rim vertices $y_1, y_2, y_3$ and 8 interior vertices), 9 triangles and 4 quadrilaterals, and 23 edges. Its rim $(y_1, y_2, y_3)$ is sent to $(X, D, T)$ for cap 3 and to $(D, U, T)$ for cap 4.

The *designated edge* of a weak cap is the image of the rim edge $y_1 y_2$ of the template: $XD$ for cap 3 and $DU$ for cap 4.

For cap 3 only, before placement, $y_1$ is moved, in the coordinates of the template, to $S + 2^{96}(y_1 - S)$, where $S$ is the interior vertex of the template such that the two faces of the template at $y_1$ both contain the edge $y_1 S$. So this changes only those two faces and keeps them planar. Cap 4 uses the template unchanged. Like the stretch factors, the factor $2^{96}$ is a design parameter (section 3.5).

The two designated edges $XD$ and $DU$ are distinct seams, and each is an edge of the quadrilateral face $X D U r_0$ of cap 0.

**Guards.** The *guard* of a weak cap is a triangle inside the quadrilateral face $X D U r_0$ that shares the designated edge with that cap. In the check of local lemma 2 it stands in for the quadrilateral face (section 4.5):

- the guard of cap 3 is the triangle $X D U$;
- the guard of cap 4 is the triangle $D U r_0$.

Each guard lies inside the quadrilateral $X D U r_0$, because its three vertices are vertices of that convex quadrilateral. The coplanarity and the containment are checked exactly with rationals.

### 3.4 Placement and convexity

Each template is given by rational coordinates $(a, b, h)$, where $h$ is the height. A cap is placed in three steps:

1. the heights $h$ are multiplied by the height factor $2^{-528}$ (the same for all caps);
2. the stretch of section 3.1 (strong caps) or of section 3.3 (cap 3) is applied;
3. a rational affine map sends the three rim vertices of the template to the prescribed frame points, and sends the direction of $h$ to a fixed rational vector, the *height vector* of the cap (one for each cap).

The frame points, the stretch factors $\lambda$, the factor $2^{96}$ and the five height vectors are recorded in `construction.json`.

Convexity is checked exactly with rationals:

- every face is planar;
- every vertex not on a face lies strictly on the inner side of the supporting plane of that face. These are 37,113 strict sign checks ($= 141 \cdot 269 - 3 \cdot 260 - 4 \cdot 9$).

Also checked: each vertex is an extreme point; each true edge lies on two faces with different planes; the edges between different caps are exactly the eight seams of section 3.1. Hence the listed faces are the faces of a closed convex polyhedron with these 141 vertices.

### 3.5 Remark on the design

This remark is for reproducing the numbers; the argument of section 4 uses only the resulting rational coordinates. The frame is designed so that the placed caps keep shapes close to their templates. With $\lambda = 200$ for caps 0 and 1 and the factor $2^{96}$ for cap 3 chosen, the remaining frame points and the third $\lambda$ are solved numerically from the side lengths of the rims at 4600 bits and rounded to multiples of $2^{-4096}$. The third coordinate of $D$ is then solved exactly so that $X, D, U, r_0$ are coplanar. The script `design.py` recomputes the frame, the stretch factors and the height vectors, and checks that they equal the rationals of `construction.json`.

## 4. Why every edge unfolding overlaps

The argument has two parts. Two local lemmas, one for each kind of cap, say that a cap that unfolds in one piece produces an overlap; for a weak cap, its designated edge must also be glued. A counting argument over the eight seams then shows that in every edge unfolding some cap satisfies the hypothesis of its local lemma.

### 4.1 Gluing tree and connected caps

Fix an edge unfolding of the solid. Its glued edges form a connected graph on the 269 faces, the *dual graph* of the glued edges, in which two faces are joined when they share a glued edge.

> **Definition (gluing tree).** A *gluing tree* $T^*$ of the edge unfolding is a spanning tree of the dual graph of its glued edges (a dual spanning tree).

$T^*$ has 268 edges. The edges of $T^*$ alone fix the placement of every face up to a motion of the plane, so an overlap found along $T^*$ is an overlap of the unfolding. From here on, an edge is called *glued* if it is in $T^*$ and *cut* otherwise.

> **Definition (connected cap).** A cap is *connected* with respect to $T^*$ if its faces are connected using only interior edges of the cap that belong to $T^*$.

### 4.2 The two local lemmas

> **Local lemma 1 (strong caps).** If a strong cap is connected, then two of its faces overlap.

> **Local lemma 2 (weak caps).** If a weak cap is connected and its designated edge is in $T^*$, then two faces of the cap overlap, or a face of the cap overlaps the quadrilateral face $X D U r_0$.

Both lemmas are checked by computer on a single cap (section 5); section 4.5 explains why such a check gives an overlap of the whole unfolding.

### 4.3 Counting

> **Counting lemma.** Let $k$ be the number of seams not in $T^*$. Then at least $k + 1$ caps are connected.

*Proof.* Remove from $T^*$ the $8 - k$ seams that are in $T^*$. What remains is a forest with $268 - (8 - k)$ edges on 269 faces, so it has $269 - (268 - (8 - k)) = 9 - k$ components. No remaining edge joins two different caps, so each component lies in one cap. Each cap gives at least one component, and a cap that is not connected gives at least two. The excess over 5 is $4 - k$, so at most $4 - k$ caps are not connected, and at least $5 - (4 - k) = k + 1$ caps are connected. ∎

### 4.4 Case analysis

If a strong cap is connected, local lemma 1 gives an overlap.

Otherwise all connected caps are weak, and by the counting lemma there are at least $k + 1$ of them. Their designated edges $XD$ and $DU$ are distinct seams, and only $k$ seams are missing from $T^*$, so some connected weak cap has its designated edge in $T^*$. Local lemma 2 gives an overlap.

### 4.5 From local to global

The local lemmas are checked on a cap in isolation; for local lemma 2, the guard is attached to the cap along the designated edge. The restriction of the global placement to a connected cap is congruent to the local development along the same tree edges, since each glued edge has its two faces on opposite sides and the faces are non-degenerate convex polygons.

For local lemma 2: when the designated edge is in $T^*$, the quadrilateral face is placed across it from the cap, and the guard, which is a part of the quadrilateral, is placed as in the local development.

So an intersection of open interiors found locally is present in the unfolding, and an overlap with the guard is an overlap with the quadrilateral face $X D U r_0$.

## 5. Checking the local lemmas

**Triangulation.** For computation, polygonal faces are split into triangles. The auxiliary diagonals are always glued and are not edges of the polyhedron; the counts of sections 2 to 4 do not include them. Two triangles of the same true face are never used as the overlapping pair. An intersection of the open interiors of triangles of two distinct true faces is an intersection of the open interiors of those faces.

### 5.1 Local lemma 1: rim-rooted forests and the cover

The check of local lemma 1 turns the connectivity of a strong cap into a combinatorial object on the strong-cap template, the rim-rooted forest, and covers all such forests by finitely many conditions, each of which forces an overlap.

> **Definition (rim-rooted forest).** A *rim-rooted forest* of the strong-cap template is a set of interior edges of the template which, together with all vertices of the template, forms a forest with exactly three components, each containing exactly one of the three rim vertices $x, u, y$.

> **Rim-rooted forest lemma.** Let $C$ be a strong cap that is connected with respect to $T^*$. Then the cut interior edges of $C$, together with the vertices of $C$ other than $D$, form a forest with exactly three components, each containing exactly one of the images of the three rim vertices of the template ($X, U, W$ for cap 0; the rim for caps 1 and 2).

*Proof.* The cut edges form a spanning tree $T$ of the vertex graph of the solid: they are the true edges not crossed by $T^*$; a cycle of cut edges would separate faces joined by $T^*$, and by Euler's formula there are $V - 1$ of them, where $V$ is the number of vertices of the solid. So the set $F_C$ of cut interior edges of $C$ is acyclic. Let $V_C, E_C, m_C$ be the numbers of vertices, edges and faces of $C$, and $\rho$ the number of rim vertices of $C$ (3 for caps 1 and 2; 4 for cap 0). The rim has $\rho$ edges. Since $C$ is connected, $m_C - 1$ interior edges are glued, and Euler's formula for the disk, $V_C - E_C + m_C = 1$, gives
$$|F_C| = (E_C - \rho) - (m_C - 1) = V_C - \rho.$$
So $F_C$ has $\rho$ components on the $V_C$ vertices of $C$. From an interior vertex, the path in $T$ to a vertex outside $C$ stays on interior edges of $C$ until it first meets a rim vertex; so every component contains a rim vertex, hence exactly one. For cap 0 the vertex $D$ lies on no interior edge, so $\{D\}$ is one of the four components; the other three contain $X, U, W$. ∎

So the cut interior edges of a connected strong cap form a rim-rooted forest of the template.

**Count (exact).** The strong-cap template has 2,247,851,612,225,363,333,449,728 rim-rooted forests: the determinant of the Laplacian of its vertex graph with the three rim rows and columns removed.

**Clauses and the cover (exact).** A *clause* is a condition on a rim-rooted forest, of one of two kinds:

- a *path clause* is a dual path in the template; a forest satisfies it if none of the edges crossed by the path is in the forest;
- a *leaf clause* is a condition on the cut edges around an interior vertex, of the same form as the leaf clauses of the other two solids ([`proof.md`](proof.md)).

A *cover* is a finite list of clauses such that every rim-rooted forest satisfies at least one of them. The cover used here has 549 clauses: 349 path clauses and 200 leaf clauses. A CNF formula with 7,629 variables and 68,591 CNF clauses encodes "a rim-rooted forest that satisfies none of the 549 clauses"; it is unsatisfiable, with a DRAT proof checked by `drat-trim`. So every rim-rooted forest satisfies at least one clause. The cover is combinatorial and serves all three strong caps.

**Reduction to the template shape.** The overlap checks for strong caps use the template shape near the stretched corner. In each strong cap, the stretched corner ($X$ in caps 0 and 1, $W$ in cap 2), written $x^+$, is moved back to
$$x^- = r_i + (x^+ - r_i)/\lambda$$
on the segment $r_i x^+$. The two faces at $x^+$ both contain $r_i$, so the two triangles with $x^-$ in place of $x^+$ lie inside the actual faces; in cap 0, the triangle $x^- U r_0$ lies inside the triangle $X U r_0$, which lies inside the quadrilateral face. The only interior edge at $x^+$ is $x^+ r_i$, which has the same line as $x^- r_i$, so every hinge line is unchanged. Hence developing these triangles along glued interior edges gives the restriction of the development of the actual faces, and an overlap of the smaller triangles is an overlap of the actual faces. The checks below use these triangles, in the exact rational coordinates of the solid with $x^-$ computed exactly. Exact checks: $x^-$ lies on the segment $r_i x^+$ strictly between its ends; the quadrilateral is planar and strictly convex and contains $X, U, r_0$ as vertices.

**Overlap for each clause.** On each of the three strong caps, every clause of the cover is checked to force an overlap.

- *Path clauses.* The faces of the path are laid out rigidly along the glued edges of the path, and two faces of the path have intersecting open interiors. This is checked with outward-rounded 3072-bit intervals by the *separating axis test*: two triangles have intersecting open interiors when, in both directions, for each directed edge of one triangle some vertex of the other lies strictly on its inner side.
- *Leaf clauses.* The relative displacement of two faces is bounded by a leading term plus an explicit error bound, as in [`proof.md`](proof.md); the inequality that forces their open interiors to intersect is checked for all forests satisfying the clause. The coordinates used here are computed at 6144 bits, and the inequalities are checked with outward-rounded 4096-bit intervals. The lemma behind this is the overlap lemma for leaves of [`proof.md`](proof.md) (lemmas 2 to 6 and theorem A; lemma 7 there concerns seed paths and is not used).
- *Result.* In each of the three strong caps, 349 of 349 path clauses and 200 of 200 leaf clauses pass.

Together: if a strong cap is connected, its cut interior edges form a rim-rooted forest, this forest satisfies some clause of the cover, and that clause forces two faces of the cap to overlap.

### 5.2 Local lemma 2: spanning trees of a weak cap

Local lemma 2 is checked on each of the two weak caps with their actual coordinates (cap 3 with $y_1$ moved), with the guard attached along the designated edge. Consider the local dual graph on 14 faces, the 13 faces of the cap and the guard; the guard is a leaf of it. If the cap is connected and the designated edge is in $T^*$, the glued edges contain a spanning tree of this local graph. There are 10,264 such spanning trees for each weak cap (matrix-tree count; also enumerated).

For each weak cap the same list of 186 dual paths is used, on the triangulated cap together with the guard. Each path, when developed, has two end triangles, from distinct true faces or the guard, with intersecting open interiors. This is checked with outward-rounded 4096-bit intervals by the separating axis test. The smallest strict inequality is about $2^{-1439}$ for cap 3 and about $2^{-1247}$ for cap 4.

Each path requires a set of true edges (the edges it crosses). Among these sets, 54 are inclusion-minimal, and they suffice: enumerating all 10,264 spanning trees, every tree contains all edges of at least one of the 54 sets, hence all edges of some verified path. A spanning tree that contains all edges of a path places the end faces as in the development of that path. So every spanning tree, and hence every gluing tree in the situation of local lemma 2, gives an overlap.

## 6. Running the check

Needed: Python 3.11 or newer, `python-flint`, and `drat-trim` on the command path; `mpmath` is needed only for `design.py`. From `vertex141/`:

```sh
python3 verify.py
```

This takes about 11 seconds on our machine. With `uv`:

```sh
uv run --python 3.12 --with python-flint --with mpmath python verify.py
```

`verify.py` rebuilds the coordinates from `construction.json` and the two templates and compares them byte for byte with `solid.json.gz`; checks convexity, the caps and the seams (section 3.4); and checks both local lemmas (section 5).

Two further commands:

- `python3 design.py` checks the design (section 3.5);
- `python3 construct.py solid.json` writes the coordinates and faces as JSON.

Output of `verify.py` (the three strong-cap lines may appear in another order, since they run in parallel):

```text
141 extreme vertices, 408 ridges, 269 facets, 37113 strict support signs; five disks, eight seams, two distinct guard edges.
Strong-cap three-root forest cover verified.
{"cell": 0, "paths": 349, "leaves": 200, "ear_vertex": 3, "path_bits": 3072, "chart_bits": 6144, "fan_bits": 4096}
{"cell": 2, "paths": 349, "leaves": 200, "ear_vertex": null, "path_bits": 3072, "chart_bits": 6144, "fan_bits": 4096}
{"cell": 1, "paths": 349, "leaves": 200, "ear_vertex": null, "path_bits": 3072, "chart_bits": 6144, "fan_bits": 4096}
Verified 349 paths and 200 fan clauses in each of the three strong caps.
{
  "source_sha256": "24330dc2bb023ebd93f2d1b9b25a1f7df71cf478254268edf16ae5e29b32c8ee",
  "cells": [
    {
      "cell": 3,
      "tip": 1,
      "quadrilateral": [
        0,
        3,
        1,
        5
      ],
      "trees": 10264,
      "paths": 186,
      "minimal_paths": 54,
      "guard_paths": 104,
      "interval_bits": 4096,
      "minimum_margin_log2": -1439
    },
    {
      "cell": 4,
      "tip": 5,
      "quadrilateral": [
        0,
        3,
        1,
        5
      ],
      "trees": 10264,
      "paths": 186,
      "minimal_paths": 54,
      "guard_paths": 104,
      "interval_bits": 4096,
      "minimum_margin_log2": -1247
    }
  ]
}
Verified all local conditions for the five-cap counting argument.
```

Reading the output:

- A `cell` is a cap placed in the solid, numbered as in section 3.1.
- `ridges` are true edges, `facets` are faces, `disks` are caps; `three-root forest` means rim-rooted forest; `fan clauses` are leaf clauses; `guard edges` are the designated edges (the edges shared with the guards).
- Vertex numbers: 0 is $X$, 1 is $U$, 2 is $W$, 3 is $D$, 4 is $T$, 5 is $r_0$. So `"quadrilateral": [0, 3, 1, 5]` is the face $X D U r_0$, and `"ear_vertex": 3` is $D$, the vertex added to the triangle $X U r_0$ (section 3.2).
- `tip` is the third vertex of the guard: $U$ for cap 3, $r_0$ for cap 4.
- In the strong-cap lines, `path_bits` is the interval precision of the path clauses, `chart_bits` the precision of the coordinates used for the leaf clauses, and `fan_bits` the interval precision of the leaf-clause inequalities (section 5.1). In the weak-cap entries, `trees`, `paths`, `minimal_paths` and `interval_bits` are the numbers of section 5.2, and `guard_paths` is the number of the 186 paths that have the guard at one end.
- `source_sha256` is the SHA-256 of the decompressed `solid.json.gz`.
- `minimum_margin_log2` is the base-2 logarithm of the smallest strict inequality of the weak-cap path checks (section 5.2).

## 7. Files

All paths are in [`vertex141/`](../vertex141/).

| Path | Contents |
|---|---|
| `construction.json` | The frame points, the stretch factors $\lambda$, the factor $2^{96}$, the height vectors |
| `construct.py`, `vectors.py`, `geometry.py` | Building the solid from the construction and the two templates |
| `verify.py` | Convexity, caps and seams (section 3.4); runs `strong.py` and `weak.py` |
| `strong.py`, `chart.py` | Local lemma 1 (section 5.1: reduction and overlaps) and the cover. `strong.py` uses `python/durer/certify.py` of this repository for the leaf-clause inequalities |
| `weak.py`, `trees.py` | Local lemma 2 (section 5.2) |
| `design.py`, `design_tools.py` | The design of the frame (section 3.5) |
| `solid.json.gz` | All 141 rational coordinates and the 269 faces, in the coordinates of the solid, with the faces of each cap |
| `viewer.html` | A page to look at the solid |
| `strong_cap/` | The strong-cap template (`cap.json`, `topology.json`), the clauses (`paths.jsonl`, `leaves.jsonl`), the DRAT proof (`coverage.drat.gz`), `check.py` for the CNF, `hinges.py` for the development of paths |
| `weak_cap/` | The weak-cap template with its 186 paths (`cap.json`), `develop.py`, `tree_cover.py`, `verify_polygons.py` |

`viewer.html` is one offline HTML file with two views. The first is a schematic that keeps how the faces connect and spreads the vertices apart. The second shows the solid in true proportions at one common scale, where vertices that are very close, such as $U$, $D$ and $T$, coincide on the screen. Both views colour the quadrilateral face $X D U r_0$ and the two weak caps.

## 8. What is not done

- The lemmas have not been checked by a person: that a forest satisfying a path clause places the faces of the path as in its development, the overlap lemma for leaves of [`proof.md`](proof.md), the rim-rooted forest lemma, the reduction to the template shape (section 5.1), and the argument of section 4 (the gluing tree, the counting, the case analysis, the step from local to global).
- The code of the checker has not been read by a person.
- Only the height factor $2^{-528}$ is checked.
- We do not know whether a convex polyhedron with fewer than 141 vertices and no net exists.
