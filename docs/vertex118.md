# A convex polyhedron with 118 vertices and no net

This page describes a convex polyhedron with 118 vertices and rational coordinates for which, by the proof draft below, every edge unfolding overlaps; its files are in [`vertex118/`](../vertex118/). It uses the two cap templates of the 132-vertex solid of [`vertex132.md`](vertex132.md), but has two strong caps instead of three and four weak caps instead of one (section 3.4); the other solids of the repository are described in the [README](../README.md), in [`proof.md`](proof.md), in [`vertex141.md`](vertex141.md) and in [`vertex132.md`](vertex132.md). This page gives the whole argument, except for the form of the leaf clauses and the overlap lemma behind them, for which it refers to [`proof.md`](proof.md).

> [!IMPORTANT]
> **Status: proof draft; the finite computation is complete.** All computer checks pass. The local lemmas, including the error estimate for the fans behind the leaf clauses, and their application to this solid have not yet been checked by the collaborators (section 8). The claim is made for one solid only.

## 1. Edge unfoldings and overlap

The claim of section 2 is about edge unfoldings of one convex polyhedron. The edges of the polyhedron are called *true edges*, to distinguish them from auxiliary edges used only in computation (section 5).

> **Definition (edge unfolding).** An *edge unfolding* of a convex polyhedron $P$ is obtained by cutting the surface of $P$ along some of its true edges (the *cut edges*), so that the faces of $P$ stay connected through the true edges not cut (the *glued edges*), and laying all faces of $P$ in the plane so that each glued edge has its two faces on opposite sides.

> **Definition (overlap).** An edge unfolding *overlaps* if two distinct faces have intersecting open interiors.

Contact of two faces along edges or at points does not count as an overlap. A polyhedron has a *net* if some edge unfolding of it does not overlap.

## 2. The claim

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates and 118 vertices such that every edge unfolding of it overlaps.

The claim is made for one solid, built in section 3. Its construction contains a *height factor* (section 3.5), which scales the heights of the caps and is fixed at $2^{-528}$; nothing is claimed for other values of the height factor.

Data of the solid:

- 118 vertices, all of them extreme points;
- 330 true edges;
- 214 faces: 196 triangles and 18 quadrilaterals;
- Euler's formula: $118 - 330 + 214 = 2$;
- all coordinates rational.

Comparison with the other solids. There, $s$ is the vertical squeeze factor of the solid; the 141-, 132- and 118-vertex solids have no such parameter and instead have the one fixed height factor.

| | Barish's solid | 168-vertex candidate | 141-vertex solid | 132-vertex solid | 118-vertex solid |
|---|---|---|---|---|---|
| Vertices | 276 | 168 | 141 | 132 | 118 |
| Shape | tetrahedron with four equal caps | tetrahedron with four equal caps | five caps of two kinds on a frame of five vertices | four caps of two kinds on a tetrahedron | six caps of two kinds on a frame of six vertices (section 3) |
| Faces | triangles | triangles | triangles and quadrilaterals | triangles and quadrilaterals | triangles and quadrilaterals |
| Range of the claim | every $0 < s \le 2^{-128}$ | every $0 < s \le 2^{-128}$ | the single height factor $2^{-528}$ | the single height factor $2^{-528}$ | the single height factor $2^{-528}$ |

## 3. Construction

### 3.1 Frame and caps

The solid is assembled from six pieces of surface, the caps, placed on six points, the frame.

- The *frame* consists of the six points $X, U, W, T, D, E$ of the solid.
- A *cap* is a disk made of faces of the solid. The boundary of a cap is its *rim*. The vertices of a cap not on its rim are its *interior vertices*, and the edges of a cap not on its rim are its *interior edges*.
- The surface of the solid is divided into six caps, numbered 0 to 5. Two caps meet only along *seams*: the ten true edges $XD, DU, UW, WX, WE, ET, TX, DT, UT, EU$ of the solid. Each seam lies between two different caps.

A *template* is the coordinates of a cap before it is placed in the solid. Caps are of two kinds, *strong* and *weak*, and the caps of each kind are placed copies of one template, some of them with corners moved (strong: section 3.2; weak: section 3.3). The two kinds differ in when they force an overlap (section 4.2): a strong cap whenever it unfolds in one piece, a weak cap when in addition its designated edge is glued. In the table, the rim of each cap is given as a cycle along its edges, and the count of interior vertices excludes the rim vertices. The designated edges and the guards of the weak caps are defined in section 3.3.

| Cap | Kind | Rim | Interior vertices | Faces | Designated edge | Guard |
|---|---|---|---|---|---|---|
| 0 | strong | $X D U W$ | 40 | 80 triangles, 1 quadrilateral | | |
| 1 | strong | $W E T X$ | 40 | 80 triangles, 1 quadrilateral | | |
| 2 | weak | $X D T$ | 8 | 9 triangles, 4 quadrilaterals | $XD$ | $X D U$ |
| 3 | weak | $D U T$ | 8 | 9 triangles, 4 quadrilaterals | $DU$ | $D U r_0$ |
| 4 | weak | $W E U$ | 8 | 9 triangles, 4 quadrilaterals | $WE$ | $W E T$ |
| 5 | weak | $E T U$ | 8 | 9 triangles, 4 quadrilaterals | $ET$ | $E T r_1$ |

Vertex count: $6 + 2 \cdot 40 + 4 \cdot 8 = 118$.

### 3.2 Strong caps and their quadrilaterals

**Strong-cap template.** The strong-cap template is the 43-vertex template of the 132-vertex solid ([`vertex132.md`](vertex132.md), section 3.2): a disk with 43 vertices (the rim vertices $x, u, y$ and 40 interior vertices), 81 triangles, and 123 edges, of which 120 are interior. The rim vertex $x$ lies on exactly two triangles of the template, and they share one interior vertex, written $r$: the triangles are $x u r$ and $y x r$, and both contain the edge $x r$.

Before placement, the corner $x$ is replaced by the frame point $X$, in the coordinates of the template after the height factor is applied (section 3.5). All other vertices are kept, so this changes only the two triangles at $x$, which stay triangles. Caps 0 and 1 use the same point $X$, so they have the same shape before placement. After this replacement, the rim $(x, u, y)$ is sent to

- $(X, U, W)$ for cap 0;
- $(W, T, X)$ for cap 1.

The image of $r$ in strong cap $i$ is written $r_i$. The image of the triangle $x u r$ is the triangle $X U r_0$ in cap 0 and $W T r_1$ in cap 1.

**Quadrilaterals.** As was done to one strong cap of the 141-vertex solid ([`vertex141.md`](vertex141.md), section 3.2), these two triangles are widened in the solid: the point $D$ is placed in the plane of $X U r_0$, and the triangle is replaced by the convex quadrilateral face $X D U r_0$; likewise $E$ is placed in the plane of $W T r_1$, and the triangle is replaced by the convex quadrilateral face $W E T r_1$. So the rim of cap 0 has the two edges $XD$ and $DU$ instead of $XU$, and the rim of cap 1 has $WE$ and $ET$ instead of $WT$; this gives each quadrilateral two edges on which a weak cap is attached (section 3.3). The point $D$ lies on no interior edge of cap 0, and $E$ on no interior edge of cap 1. Apart from this one face, each strong cap has the faces of the template with $x$ replaced.

### 3.3 Weak caps, designated edges and guards

**Weak-cap template.** The weak-cap template is the template of the 132-vertex solid ([`vertex132.md`](vertex132.md), section 3.3; in our notes it is called case-1126): a disk with 11 vertices (three rim vertices $y_1, y_2, y_3$ and 8 interior vertices), 9 triangles and 4 quadrilaterals, and 23 edges. Its vertices are numbered as in [`weak_cap/cap.json`](../vertex118/weak_cap/cap.json): $0 = y_1$, $1 = y_2$, $2 = y_3$, and $3 = S$, where $S$ is the interior vertex such that the two faces of the template at $y_1$ both contain the edge $y_1 S$. The rim $(y_1, y_2, y_3)$ is sent to

- $(X, D, T)$ for cap 2;
- $(D, U, T)$ for cap 3;
- $(W, E, U)$ for cap 4;
- $(E, T, U)$ for cap 5.

The *designated edge* of a weak cap is the image of the rim edge $y_1 y_2$ of the template: $XD$, $DU$, $WE$, $ET$ for caps 2, 3, 4, 5. These are four distinct seams, and each is an edge of one of the two quadrilateral faces $X D U r_0$ and $W E T r_1$.

**Moves in caps 2 and 4.** For caps 2 and 4 only, two vertices of the template are moved before placement, in the coordinates of the template after the height factor is applied, in this order:

1. $y_1$ is moved to $S + 2^{96}(y_1 - S)$, as in the 132-vertex solid. This changes only the two faces at $y_1$, which both contain the edge $y_1 S$, and keeps them planar.
2. $y_2$ is moved. The vertex $y_2$ lies on exactly two quadrilateral faces of the template, $(y_1, y_2, 6, S)$ and $(y_2, 10, 8, 4)$; its other faces are triangles. The quadrilateral $(5, S, 6, 7)$ shares the edge $S\,6$ with the first of them and does not contain $y_2$. The vertex $y_2$ is moved along the line in which the planes of the two quadrilaterals through $y_2$ meet, by $31/32$ of the displacement along this line that would bring $y_2$ onto the plane of the quadrilateral $(5, S, 6, 7)$. Since $y_2$ stays on both planes, every face stays planar.

Caps 3 and 5 use the template with only the height factor applied. Like the replaced corner of the strong caps, the factors $2^{96}$ and $31/32$ are design parameters (section 3.6).

**Guards.** The *guard* of a weak cap is a triangle inside one of the two quadrilateral faces that shares the designated edge with that cap. In the check of local lemma 2 it stands in for the quadrilateral face (section 4.5):

- the guard of cap 2 is the triangle $X D U$, and that of cap 3 is $D U r_0$, both inside $X D U r_0$;
- the guard of cap 4 is the triangle $W E T$, and that of cap 5 is $E T r_1$, both inside $W E T r_1$.

Each guard lies inside its quadrilateral, because its three vertices are vertices of that convex quadrilateral. The coplanarity and the containment are checked exactly with rationals.

### 3.4 Relation to the other solids

The 168-vertex candidate ([`small.md`](small.md)) uses four caps with 41 interior vertices each, and the 132-vertex solid uses three caps with 40 interior vertices and one with 8. In the 118-vertex solid, two weak caps are attached to each of the two strong caps, through the quadrilateral faces of section 3.2. Compared with the 132-vertex solid, this has 16 fewer interior vertices ($2 \cdot 40 + 4 \cdot 8 = 112$ instead of $3 \cdot 40 + 8 = 128$) and 2 more frame vertices (6 instead of 4).

### 3.5 Placement and convexity

Each template is given by rational coordinates $(a, b, h)$, where $h$ is the height. A cap is placed in three steps:

1. the heights $h$ are multiplied by the height factor $2^{-528}$ (the same for all caps);
2. the vertices are moved as in section 3.2 (strong caps: $x$ replaced by $X$) or section 3.3 (caps 2 and 4: first $y_1$, then $y_2$);
3. a rational affine map sends the three rim vertices of the template to the prescribed frame points, and sends the direction of $h$ to a fixed rational vector, the *height vector* of the cap (one for each cap).

So, in the strong caps, the corner $x$ is replaced by $X$ before the affine placement. For cap 0 the three rim vertices after step 2 are already $X, U, W$ and its height vector is $(0, 0, 1)$, so cap 0 is placed by the identity map.

The six frame points and the six height vectors are recorded in [`construction.json`](../vertex118/construction.json); the factors $2^{96}$ and $31/32$ are fixed in [`construct.py`](../vertex118/construct.py).

Convexity is checked exactly with rationals:

- every face is planar;
- every vertex not on a face lies strictly on the inner side of the supporting plane of that face. These are 24,592 strict sign checks ($= 118 \cdot 214 - 3 \cdot 196 - 4 \cdot 18$).

Also checked: each vertex is an extreme point; each true edge lies on two faces with different planes; the edges between different caps are exactly the ten seams of section 3.1; each designated edge lies between its weak cap and the quadrilateral face of section 3.2. Hence the listed faces are the faces of a closed convex polyhedron with these 118 vertices.

### 3.6 Remark on the design

This remark is for reproducing the numbers; the argument of section 4 uses only the resulting rational coordinates. The frame is designed so that the placed caps keep shapes close to their templates. As a guide, the frame was laid out so that a half-turn exchanges $X$ with $W$, $U$ with $T$, and $D$ with $E$. The frame points $U$ and $W$ are the rim vertices $u$ and $y$ of the template after the height factor. The inputs are the height of $X$ and the direction of $X$ seen from $U$ (azimuth $-104^\circ$). Two unknowns, the distance from $U$ to $X$ and an angle that fixes the position of $T$, are solved numerically at 4600 bits so that the rims of the two weak-cap shapes (with and without the moves of section 3.3) keep their side ratios and angles and a half-turn exchanges $X$ with $W$ and $U$ with $T$; $D$ is then fixed in the plane of $X U r_0$, and $E$ is the image of $D$ under this half-turn. The points are rounded to multiples of $2^{-4096}$. After rounding, the third coordinates of $D$ and $E$ are solved exactly so that the two quadrilaterals $X D U r_0$ and $W E T r_1$ are planar again. The script [`design.py`](../vertex118/design.py) recomputes the six frame points and the six height vectors, and checks that they equal the rationals of `construction.json`.

## 4. Why every edge unfolding overlaps

The argument has two parts. Two local lemmas, one for each kind of cap, say that a cap that unfolds in one piece produces an overlap; for a weak cap, its designated edge must also be glued. A counting argument over the ten seams then shows that in every edge unfolding some cap satisfies the hypothesis of its local lemma.

### 4.1 Gluing tree and connected caps

Fix an edge unfolding of the solid. Its glued edges form a connected graph on the 214 faces, the *dual graph* of the glued edges, in which two faces are joined when they share a glued edge.

> **Definition (gluing tree).** A *gluing tree* $T^*$ of the edge unfolding is a spanning tree of the dual graph of its glued edges (a dual spanning tree).

$T^*$ has 213 edges. The edges of $T^*$ alone fix the placement of every face up to a motion of the plane, so an overlap found along $T^*$ is an overlap of the unfolding. From here on, an edge is called *glued* if it is in $T^*$ and *cut* otherwise.

> **Definition (connected cap).** A cap is *connected* with respect to $T^*$ if its faces are connected using only interior edges of the cap that belong to $T^*$.

### 4.2 The two local lemmas

> **Local lemma 1 (strong caps).** If cap 0 or cap 1 is connected, then two of its faces overlap.

> **Local lemma 2 (weak caps).** If a weak cap is connected and its designated edge is in $T^*$, then two faces of the cap overlap, or a face of the cap overlaps the quadrilateral face that contains its guard ($X D U r_0$ for caps 2 and 3, $W E T r_1$ for caps 4 and 5).

Both lemmas are checked by computer on a single cap (section 5); section 4.5 explains why such a check gives an overlap of the whole unfolding.

### 4.3 Counting

> **Counting lemma.** Let $k$ be the number of seams not in $T^*$. Then at least $k + 1$ caps are connected.

*Proof.* Remove the $10 - k$ seams in $T^*$ from $T^*$. What remains is a forest with $213 - (10 - k) = 203 + k$ edges on 214 faces, so it has $214 - (203 + k) = 11 - k$ components. No remaining edge joins two different caps, so each component lies in one cap. Each cap gives at least one component, and a cap that is not connected gives at least two. If $c$ caps are not connected, then $6 + c \le 11 - k$, so $c \le 5 - k$, and at least $6 - (5 - k) = k + 1$ caps are connected. ∎

### 4.4 Case analysis

If a strong cap is connected, local lemma 1 gives an overlap.

Otherwise, by the counting lemma, at least $k + 1$ weak caps are connected. Their designated edges are distinct seams, and only $k$ seams are not in $T^*$; so the designated edge of at least one connected weak cap is in $T^*$. Local lemma 2 gives an overlap.

### 4.5 From local to global

The local lemmas are checked on a cap in isolation; for local lemma 2, the guard is attached to the cap along the designated edge. The restriction of the global placement to a connected cap is congruent to the local development along the same tree edges, since each glued edge has its two faces on opposite sides and the faces are non-degenerate convex polygons.

For local lemma 2: when the designated edge is in $T^*$, the quadrilateral face is placed across it from the cap, and the guard, which is a part of the quadrilateral, is placed as in the local development.

So an intersection of open interiors found locally is present in the unfolding, and an overlap with the guard is an overlap with the quadrilateral face that contains it.

## 5. Checking the local lemmas

**Triangulation.** For computation, the quadrilateral faces of the weak caps are split into triangles. The auxiliary diagonals are always glued and are not edges of the polyhedron; the counts of sections 2 to 4 do not include them. Two triangles of the same true face are never used as the overlapping pair. An intersection of the open interiors of triangles of two distinct true faces is an intersection of the open interiors of those faces.

### 5.1 Local lemma 1: rim-rooted forests and the cover

The check of local lemma 1 turns the connectivity of a strong cap into a combinatorial object on the strong-cap template, the rim-rooted forest, and covers all such forests by finitely many conditions, each of which forces an overlap. The forests, the clauses and the cover are those of the 132-vertex solid ([`vertex132.md`](vertex132.md), section 5.1), since the two strong caps have the same template.

**Restriction to a triangle.** In each strong cap, the quadrilateral face is replaced, for the checks, by the triangle it was widened from: $X U r_0$ in cap 0 and $W T r_1$ in cap 1. This gives a cap with the 43 vertices and 81 triangles of the template, with rim $X U W$ (cap 0) or $W T X$ (cap 1). The interior edges are unchanged: the edges of the quadrilateral at $r_i$ remain interior edges, the edge $XU$ (resp. $WT$) of the triangle becomes a rim edge, and $D$ (resp. $E$) is dropped. So the restricted cap is connected exactly when the actual cap is, the line of every interior edge (hinge) and the side of it on which each of its two faces lies are unchanged, and the triangle lies inside the quadrilateral. Hence an intersection of the open interiors of two distinct faces of the restricted cap is an intersection of the open interiors of two distinct faces of the actual cap. Exact checks: the quadrilateral is planar and strictly convex and contains $X, U, r_0$ (resp. $W, T, r_1$) as vertices; the triangles of the restricted cap have the same interior edges as the actual cap.

> **Definition (rim-rooted forest).** A *rim-rooted forest* of the strong-cap template is a set of interior edges of the template which, together with all vertices of the template, forms a forest with exactly three components, each containing exactly one of the three rim vertices $x, u, y$.

> **Rim-rooted forest lemma.** Let $C$ be a strong cap that is connected with respect to $T^*$, and $C'$ its restriction to a triangle. Then the cut interior edges of $C'$, together with the vertices of $C'$, form a forest with exactly three components, each containing exactly one of the three rim vertices of $C'$.

*Proof.* Since $T^*$ is a tree and $C$ is connected, the glued interior edges of $C'$ form a spanning tree of the dual graph of $C'$. Regard $C'$ as a plane graph with one outer face. Adding to this tree the dual edge of one rim edge, which joins the outer face, gives a spanning tree of the dual graph of the plane graph. By planar duality, the edges not crossed by this dual spanning tree, namely the cut interior edges and the other two rim edges, form a spanning tree of the vertex graph of $C'$. The two remaining rim edges form a path through the three rim vertices; removing them from this spanning tree leaves a forest with three components, each containing exactly one rim vertex. ∎

So the cut interior edges of a connected strong cap form a rim-rooted forest of the template.

**Clauses and the cover (exact).** A *clause* is a condition on a rim-rooted forest, of one of two kinds:

- a *path clause* is a dual path in the template; a forest satisfies it if none of the edges crossed by the path is in the forest;
- a *leaf clause* is a condition on the cut edges around an interior vertex, of the same form as the leaf clauses of the other solids ([`proof.md`](proof.md)); we also call it a *fan*.

The cover is the one of [`vertex132.md`](vertex132.md): 549 clauses, 349 path clauses and 200 leaf clauses, and every rim-rooted forest satisfies at least one of them. This is shown by the DRAT proof in [`strong_cap/`](../vertex118/strong_cap/), checked by `drat-trim`; the same proof serves both strong caps.

**Coordinates used for the checks.** In caps 0 and 1, the overlap checks use the actual coordinates of the cap in the solid, restricted to a triangle as above: the shape is the template with $x$ replaced by $X$, and no move is undone.

**Overlap for each clause.** On each of the two strong caps, every clause of the cover is checked to force an overlap.

- *Path clauses.* The faces of the path are laid out rigidly along the glued edges of the path, and two faces of the path have intersecting open interiors. This is checked with outward-rounded 3072-bit intervals by the *separating axis test*: two triangles have intersecting open interiors when, in both directions, for each directed edge of one triangle some vertex of the other lies strictly on its inner side.
- *Leaf clauses.* The relative displacement of two faces is bounded by a leading term plus an explicit error bound, as in [`proof.md`](proof.md); the inequality that forces their open interiors to intersect is checked for all forests satisfying the clause. The coordinates used here are normalised with respect to the plane through the three rim vertices of the cap and computed at 6144 bits; the heights are written as $2^{-512} H$, and the inequalities are checked with outward-rounded 4096-bit intervals. The lemma behind this is the overlap lemma for leaves of [`proof.md`](proof.md) (lemmas 2 to 6 and theorem A; lemma 7 there concerns seed paths and is not used).
- *Result.* In each of the two strong caps, 349 of 349 path clauses and 200 of 200 leaf clauses pass.

Together: if a strong cap is connected, the cut interior edges of its restriction form a rim-rooted forest, this forest satisfies some clause of the cover, and that clause forces two faces of the restriction, and hence two faces of the cap, to overlap.

### 5.2 Local lemma 2: spanning trees of a weak cap

Local lemma 2 is checked on each of the four weak caps with its actual coordinates (caps 2 and 4 with $y_1$ and $y_2$ moved), with its guard attached along the designated edge. Consider the local dual graph on 14 faces, the 13 faces of the cap and the guard; the guard is a leaf of it. If the cap is connected and the designated edge is in $T^*$, the glued edges contain a spanning tree of this local graph, obtained by adding the guard as a leaf, through the designated edge, to the glued interior edges of the cap. For each weak cap there are 10,264 such spanning trees, all of which contain the guard (matrix-tree count; also enumerated).

The weak-cap template comes with a fixed list of 186 dual paths (stored with it in [`weak_cap/cap.json`](../vertex118/weak_cap/cap.json)); for each weak cap they are used on the triangulated cap together with its guard. Each path, when developed, has two end triangles, from distinct true faces or the guard, with intersecting open interiors; 104 of the 186 paths have the guard at one end. This is checked with outward-rounded 4096-bit intervals by the separating axis test, in each of the four weak caps. The smallest strict inequality is about $2^{-1439}$ for caps 2 and 4 and about $2^{-1247}$ for caps 3 and 5.

Each path requires a set of true edges (the edges it crosses). Among these sets, 54 are inclusion-minimal, and they suffice: enumerating all 10,264 spanning trees of each weak cap, every tree contains all edges of at least one of the 54 sets, hence all edges of some verified path. A spanning tree that contains all edges of a path places the end faces as in the development of that path. So every spanning tree, and hence every gluing tree in the situation of local lemma 2, gives an overlap.

## 6. Running the check

Needed: Python 3.11 or newer, `python-flint`, and `drat-trim` on the command path; `mpmath` is needed only for `design.py`. From the repository root:

```sh
make vertex118
```

This runs `python3 verify.py` in `vertex118/` and takes about 25 seconds on our machine. With `uv`, from `vertex118/`:

```sh
uv run --python 3.12 --with python-flint --with mpmath python verify.py
```

[`verify.py`](../vertex118/verify.py) rebuilds the coordinates from `construction.json` and the two templates and compares them byte for byte with [`solid.json.gz`](../vertex118/solid.json.gz); checks convexity, the six caps, the ten seams and the four designated edges (section 3.5); and checks both local lemmas, the overlap inequalities and the cover of the spanning trees (section 5).

Two further commands:

- `make vertex118-design`, which runs `python3 design.py`, checks the design (section 3.6); it is not part of the argument;
- `python3 construct.py solid.json` writes the rational coordinates of all vertices and the faces as JSON (see [`construct.py`](../vertex118/construct.py)).

Output of `verify.py`, shortened: the two strong-cap lines may appear in the other order, since they run in parallel; `...` marks omitted fields, and of the four weak-cap entries only the first is shown.

```text
118 extreme vertices, 330 ridges, 196 triangular and 18 quadrilateral facets, 24592 strict support signs; six disks, ten seams, four distinct guarded seams.
Strong-cap three-root forest cover verified.
{"cell": 0, "rim": [0, 1, 2], "actual_quadrilateral": [0, 4, 1, 6], "subtriangle": [0, 1, 6], "extra_vertex": 4, "passed_paths": 349, "failed_paths": [], "passed_leaves": 200, "failed_leaves": [], "chart_bits": 6144, "fan_bits": 4096, "path_bits": 3072, "solid_sha256": "a8a6b183..."}
{"cell": 1, "rim": [2, 3, 0], "actual_quadrilateral": [2, 5, 3, 46], "subtriangle": [2, 3, 46], "extra_vertex": 5, "passed_paths": 349, ...}
Verified 349 paths and 200 fan clauses in each of the two strong caps.
{
  "source_sha256": "a8a6b183f828353d058aa8f72d06f6e95a6ab248df11ecbed7527f721f70fd08",
  "cells": [
    {"cell": 2, "strong_cell": 0, "tip": 1, "guard_world_face": 0, "guard_triangle": [4, 0, 1],
     "quadrilateral": [0, 4, 1, 6], "trees": 10264, "paths": 186, "certified_paths": 186,
     "guard_paths": 104, "certified_guard_paths": 104, "separated_paths": 0, "minimal_paths": 54,
     "uncovered_trees": 0, "interval_bits": 4096, "minimum_margin_log2": -1439, "failed_paths": []},
    ...
  ]
}
Verified all local conditions for the six-cap counting argument.
```

Reading the output:

- A `cell` is a cap placed in the solid, numbered as in section 3.1.
- `ridges` are true edges, `facets` are faces, `disks` are caps; `three-root forest` means rim-rooted forest; `fan clauses` are leaf clauses; `guarded seams` are the designated edges.
- Vertex numbers: 0 is $X$, 1 is $U$, 2 is $W$, 3 is $T$, 4 is $D$, 5 is $E$, 6 is $r_0$, 46 is $r_1$. So `[0, 4, 1, 6]` is the quadrilateral $X D U r_0$, and `[2, 5, 3, 46]` is $W E T r_1$.
- In the strong-cap lines, `subtriangle` is the triangle used in place of the quadrilateral and `extra_vertex` the vertex dropped by this restriction (section 5.1); `path_bits` is the interval precision of the path clauses, `chart_bits` the precision of the coordinates used for the leaf clauses, and `fan_bits` the interval precision of the leaf-clause inequalities.
- In the weak-cap entries, `strong_cell` is the strong cap whose quadrilateral contains the guard, `guard_triangle` is the guard, `tip` its vertex off the designated edge, and `guard_world_face` the number of the quadrilateral among the faces of the solid. `trees`, `paths`, `minimal_paths` and `interval_bits` are the numbers of section 5.2; `certified_paths` and `certified_guard_paths` count the paths that pass, `guard_paths` is the number of the 186 paths that have the guard at one end, and `uncovered_trees` counts the spanning trees that contain no minimal set, and `separated_paths` counts the failed paths for which a separating axis was found (both 0).
- `solid_sha256` and `source_sha256` are the SHA-256 of the decompressed `solid.json.gz`.
- `minimum_margin_log2` is the base-2 logarithm of the smallest strict inequality of the weak-cap path checks (section 5.2).

## 7. Files

All paths are in [`vertex118/`](../vertex118/); the one file used from outside it is `python/durer/certify.py`.

| Path | Contents |
|---|---|
| `construction.json` | The six frame points and the six height vectors |
| `construct.py`, `vectors.py`, `geometry.py` | Building the solid from the construction and the two templates, with the moves of sections 3.2 and 3.3 |
| `verify.py` | Convexity, caps, seams and designated edges (section 3.5); runs `strong.py` and `weak.py` |
| `strong.py` | Local lemma 1 on the two strong caps, and the check of the cover with `drat-trim` (section 5.1). `strong.py` uses `python/durer/certify.py` of this repository for the leaf-clause inequalities |
| `weak.py` | Local lemma 2 on the four weak caps (section 5.2) |
| `chart.py` | The coordinates used for the leaf clauses (section 5.1) |
| `trees.py` | The spanning trees of a weak cap with its guard (section 5.2) |
| `design.py`, `design_tools.py` | The design of the frame (section 3.6) |
| `solid.json.gz` | All 118 rational coordinates and the 214 faces, in the coordinates of the solid, with the faces of each cap |
| `strong_cap/` | The strong-cap template (`cap.json`, `topology.json`), the clauses (`paths.jsonl`, `leaves.jsonl`), the DRAT proof (`coverage.drat.gz`), `check.py` for the CNF, `hinges.py` for the development of paths |
| `weak_cap/` | The weak-cap template with its 186 paths (`cap.json`), `develop.py`, `tree_cover.py`, `verify_polygons.py` |

The files in `strong_cap/` and `weak_cap/` are the same as in `vertex132/`.

## 8. What is not done

- The local lemmas and their application to this solid have not yet been checked by the collaborators: that a forest satisfying a path clause places the faces of the path as in its development, the overlap lemma for leaves of [`proof.md`](proof.md) with its error estimate for the fans, the rim-rooted forest lemma, the restriction of the strong caps to a triangle (section 5.1), the use of the guards (section 4.5), and the argument of section 4 (the gluing tree, the counting, the case analysis, the step from local to global).
- The code of the checker has not been read by a person.
- Only the height factor $2^{-528}$ is checked.
- We do not know whether a convex polyhedron with fewer than 118 vertices and no net exists.
