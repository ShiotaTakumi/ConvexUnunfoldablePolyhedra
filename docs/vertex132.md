# A convex polyhedron with 132 vertices and no net

This page describes a convex polyhedron with 132 vertices and rational coordinates for which every edge unfolding overlaps; its files are in [`vertex132/`](../vertex132/). It is built like the 141-vertex solid of [`vertex141.md`](vertex141.md), with one weak cap fewer (section 3.4); the other solids of the repository are described in the [README](../README.md) and in [`proof.md`](proof.md). This page gives the whole argument, except for the form of the leaf clauses and the overlap lemma behind them, for which it refers to [`proof.md`](proof.md).

> [!IMPORTANT]
> **Status: proof draft; its computer part has passed.** All computer checks pass. The lemmas that connect the checks to the claim have not been checked by a person (section 8). The claim is made for one solid only.

## 1. Edge unfoldings and overlap

The claim of section 2 is about edge unfoldings of one convex polyhedron. The edges of the polyhedron are called *true edges*, to distinguish them from auxiliary edges used only in computation (section 5).

> **Definition (edge unfolding).** An *edge unfolding* of a convex polyhedron $P$ is obtained by cutting the surface of $P$ along some of its true edges (the *cut edges*), so that the faces of $P$ stay connected through the true edges not cut (the *glued edges*), and laying all faces of $P$ in the plane so that each glued edge has its two faces on opposite sides.

> **Definition (overlap).** An edge unfolding *overlaps* if two distinct faces have intersecting open interiors.

Contact of two faces along edges or at points does not count as an overlap. A polyhedron has a *net* if some edge unfolding of it does not overlap.

## 2. The claim

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates and 132 vertices such that every edge unfolding of it overlaps.

The claim is made for one solid, built in section 3. Its construction contains a *height factor* (section 3.5), which scales the heights of the caps and is fixed at $2^{-528}$; nothing is claimed for other values of the height factor.

Data of the solid:

- 132 vertices, all of them extreme points;
- 386 true edges;
- 256 faces: 252 triangles and 4 quadrilaterals;
- Euler's formula: $132 - 386 + 256 = 2$;
- all coordinates rational.

Comparison with the other solids. There, $s$ is the vertical squeeze factor of the solid; the 141- and 132-vertex solids have no such parameter and instead have the one fixed height factor.

| | Barish's solid | 168-vertex candidate | 141-vertex solid | 132-vertex solid |
|---|---|---|---|---|
| Vertices | 276 | 168 | 141 | 132 |
| Shape | tetrahedron with four equal caps | tetrahedron with four equal caps | five caps of two kinds on a frame of five vertices | four caps of two kinds on a tetrahedron (section 3) |
| Faces | triangles | triangles | triangles and quadrilaterals | triangles and quadrilaterals |
| Range of the claim | every $0 < s \le 2^{-128}$ | every $0 < s \le 2^{-128}$ | the single height factor $2^{-528}$ | the single height factor $2^{-528}$ |

## 3. Construction

### 3.1 Frame and caps

The solid is assembled from four pieces of surface, the caps, placed on the four faces of a tetrahedron, the frame.

- The *frame* consists of the four points $X, U, W, T$ of the solid, the vertices of a tetrahedron $XUWT$.
- A *cap* is a disk made of faces of the solid. The boundary of a cap is its *rim*. The vertices of a cap not on its rim are its *interior vertices*, and the edges of a cap not on its rim are its *interior edges*.
- The surface of the solid is divided into four caps, numbered 0 to 3, one on each face of the tetrahedron: the rim of each cap is a face triangle of the tetrahedron. Two caps meet only along *seams*: the six true edges $XU, UW, WX, XT, TW, TU$ of the solid, the edges of the tetrahedron. Each seam lies between two different caps.

A *template* is the coordinates of a cap before it is placed in the solid. Caps are of two kinds, *strong* and *weak*, and the caps of each kind are placed copies of one template, each with one corner moved (strong: below; weak: section 3.3). The two kinds differ in when they force an overlap (section 4.2): a strong cap whenever it unfolds in one piece, a weak cap when in addition its designated edge is glued. In the table, the rim of each cap is given as a cycle along its edges, and the count of interior vertices excludes the rim vertices. The designated edge of the weak cap is defined in section 3.3.

| Cap | Kind | Rim | Interior vertices | Faces | Designated edge |
|---|---|---|---|---|---|
| 0 | strong | $X U W$ | 40 | 81 triangles | |
| 1 | strong | $X T W$ | 40 | 81 triangles | |
| 2 | strong | $W T U$ | 40 | 81 triangles | |
| 3 | weak | $X U T$ | 8 | 9 triangles, 4 quadrilaterals | $XU$ |

Vertex count: $4 + 3 \cdot 40 + 8 = 132$.

### 3.2 Strong caps

**Strong-cap template.** The strong-cap template is a disk with 43 vertices (the rim vertices $x, u, y$ and 40 interior vertices), 81 triangles, and 123 edges, of which 120 are interior. The rim vertex $x$ lies on exactly two triangles of the template, and they share one interior vertex, written $r$: the triangles are $x u r$ and $y x r$, and both contain the edge $x r$.

Before placement, the corner $x$ is moved, in the coordinates of the template. All other vertices are kept, so this changes only the two triangles at $x$, which stay triangles. There are two kinds of move:

- in caps 0 and 1, $x$ is replaced by a point $x'$ that is not on the ray from $r$ through $x$ (so, unlike the stretch of cap 2, this move cannot be undone in the checks, and caps 0 and 1 are checked with $x'$ in place, section 5.1); caps 0 and 1 use the same point $x'$, so they have the same shape before placement. The point $x'$ is recorded in `construction.json` under `first`, in the coordinates of the template before the height factor is applied (its third coordinate is a height, and is multiplied by the height factor like all heights, section 3.5);
- in cap 2, $x$ is replaced by $r + \lambda (x - r)$, where $\lambda \approx 7.2284 \times 10^{30}$ is the *stretch factor* of cap 2, a rational number recorded in `construction.json`.

The moved corner and the stretch factor are design parameters that let the caps fit the frame (section 3.6); the overlap checks undo the stretch of cap 2 (section 5.1). After the move, the rim $(x, u, y)$ is sent to

- $(X, U, W)$ for cap 0;
- $(X, T, W)$ for cap 1;
- $(W, T, U)$ for cap 2.

The image of $r$ in strong cap $i$ is written $r_i$. In particular, the image of the triangle $x u r$ in cap 0 is the triangle face $X U r_0$ of the solid.

### 3.3 The weak cap, its designated edge and its guard

**Weak-cap template.** The weak-cap template is a disk with 11 vertices (three rim vertices $y_1, y_2, y_3$ and 8 interior vertices), 9 triangles and 4 quadrilaterals, and 23 edges. Its rim $(y_1, y_2, y_3)$ is sent to $(X, U, T)$ for cap 3.

The *designated edge* of the weak cap is the image of the rim edge $y_1 y_2$ of the template: $XU$.

Before placement, $y_1$ is moved, in the coordinates of the template, to $S + 2^{96}(y_1 - S)$, where $S$ is the interior vertex of the template such that the two faces of the template at $y_1$ both contain the edge $y_1 S$. So this changes only those two faces and keeps them planar. Like the moved corner and the stretch factor of the strong caps, the factor $2^{96}$ is a design parameter (section 3.6).

**Guard.** The *guard* of the weak cap is the triangle face $X U r_0$ of cap 0. It is a face of the solid, and it shares the designated edge $XU$ with cap 3: the seam $XU$ has the guard on one side and a face of cap 3 on the other. Local lemma 2 (section 4.2) is checked on the weak cap with the guard attached along $XU$ (section 5.2).

### 3.4 Relation to the 141-vertex solid

In the 141-vertex solid, the triangle $X U r_0$ of cap 0 is widened to a quadrilateral face $X D U r_0$ by an extra frame point $D$, and one weak cap is attached to each of the two edges $XD$ and $DU$ of that quadrilateral. In the 132-vertex solid, the edge $XU$ of the triangle $X U r_0$ is the designated edge of the only weak cap, and the counting of section 4.3 needs no second weak cap. So the frame point $D$ and the second weak cap with its 8 interior vertices are dropped, 9 vertices fewer.

### 3.5 Placement and convexity

Each template is given by rational coordinates $(a, b, h)$, where $h$ is the height. A cap is placed in three steps:

1. the heights $h$ are multiplied by the height factor $2^{-528}$ (the same for all caps);
2. the corner is moved as in section 3.2 (strong caps) or section 3.3 (the weak cap);
3. a rational affine map sends the three rim vertices of the template to the prescribed frame points, and sends the direction of $h$ to a fixed rational vector, the *height vector* of the cap (one for each cap).

The frame points, the moved corner $x'$ of caps 0 and 1, the stretch factor $\lambda$ of cap 2, the factor $2^{96}$ and the four height vectors are recorded in `construction.json`.

Convexity is checked exactly with rationals:

- every face is planar;
- every vertex not on a face lies strictly on the inner side of the supporting plane of that face. These are 33,020 strict sign checks ($= 132 \cdot 256 - 3 \cdot 252 - 4 \cdot 4$).

Also checked: each vertex is an extreme point; each true edge lies on two faces with different planes; the edges between different caps are exactly the six seams of section 3.1. Hence the listed faces are the faces of a closed convex polyhedron with these 132 vertices.

### 3.6 Remark on the design

This remark is for reproducing the numbers; the argument of section 4 uses only the resulting rational coordinates. The frame is designed so that the placed caps keep shapes close to their templates. The frame points $X, U, W$ are the rim of the shape of caps 0 and 1 itself (after the height factor and the move of $x$), so cap 0 is placed by the identity map. With the moved corner $x'$ and the factor $2^{96}$ chosen, the remaining frame point $T$ and the stretch factor $\lambda$ of cap 2 are solved numerically from the side lengths and angles of the rims at 4600 bits and rounded to multiples of $2^{-4096}$. The script `design.py` recomputes the frame, the stretch factor and the height vectors, and checks that they equal the rationals of `construction.json`.

## 4. Why every edge unfolding overlaps

The argument has two parts. Two local lemmas, one for each kind of cap, say that a cap that unfolds in one piece produces an overlap; for the weak cap, its designated edge must also be glued. A counting argument over the six seams then shows that in every edge unfolding some cap satisfies the hypothesis of its local lemma.

### 4.1 Gluing tree and connected caps

Fix an edge unfolding of the solid. Its glued edges form a connected graph on the 256 faces, the *dual graph* of the glued edges, in which two faces are joined when they share a glued edge.

> **Definition (gluing tree).** A *gluing tree* $T^*$ of the edge unfolding is a spanning tree of the dual graph of its glued edges (a dual spanning tree).

$T^*$ has 255 edges. The edges of $T^*$ alone fix the placement of every face up to a motion of the plane, so an overlap found along $T^*$ is an overlap of the unfolding. From here on, an edge is called *glued* if it is in $T^*$ and *cut* otherwise.

> **Definition (connected cap).** A cap is *connected* with respect to $T^*$ if its faces are connected using only interior edges of the cap that belong to $T^*$.

### 4.2 The two local lemmas

> **Local lemma 1 (strong caps).** If one of the caps 0, 1, 2 is connected, then two of its faces overlap.

> **Local lemma 2 (weak cap).** If cap 3 is connected and its designated edge $XU$ is in $T^*$, then two faces of cap 3 overlap, or a face of cap 3 overlaps the guard $X U r_0$.

Both lemmas are checked by computer on a single cap (section 5); section 4.5 explains why such a check gives an overlap of the whole unfolding.

### 4.3 Counting

> **Counting lemma.** If none of the three strong caps is connected, then the weak cap is connected and all six seams are in $T^*$.

*Proof.* Let $j \le 6$ be the number of seams in $T^*$, and remove them from $T^*$. What remains is a forest with $255 - j$ edges on 256 faces, so it has $256 - (255 - j) = 1 + j \le 7$ components. No remaining edge joins two different caps, so each component lies in one cap. A cap that is not connected gives at least two components, and the weak cap gives at least one. If none of the three strong caps is connected, there are at least $3 \cdot 2 + 1 = 7$ components. So equality holds: $j = 6$, that is, all six seams are in $T^*$, and the weak cap gives exactly one component, that is, it is connected. ∎

### 4.4 Case analysis

If a strong cap is connected, local lemma 1 gives an overlap.

Otherwise, by the counting lemma, the weak cap is connected and every seam is in $T^*$, in particular its designated edge $XU$. Local lemma 2 gives an overlap.

### 4.5 From local to global

The local lemmas are checked on a cap in isolation; for local lemma 2, the guard is attached to the cap along the designated edge. The restriction of the global placement to a connected cap is congruent to the local development along the same tree edges, since each glued edge has its two faces on opposite sides and the faces are non-degenerate convex polygons.

For local lemma 2: when $XU$ is in $T^*$, the face $X U r_0$ is placed across it from the cap, which is where the guard lies in the local development, since the guard is that face itself.

So an intersection of open interiors found locally is present in the unfolding, and an overlap with the guard is an overlap with the face $X U r_0$.

## 5. Checking the local lemmas

**Triangulation.** For computation, the four quadrilateral faces, all in the weak cap, are split into triangles. The auxiliary diagonals are always glued and are not edges of the polyhedron; the counts of sections 2 to 4 do not include them. Two triangles of the same true face are never used as the overlapping pair. An intersection of the open interiors of triangles of two distinct true faces is an intersection of the open interiors of those faces.

### 5.1 Local lemma 1: rim-rooted forests and the cover

The check of local lemma 1 turns the connectivity of a strong cap into a combinatorial object on the strong-cap template, the rim-rooted forest, and covers all such forests by finitely many conditions, each of which forces an overlap. The forests, the clauses and the cover are those of the 141-vertex solid ([`vertex141.md`](vertex141.md), section 5.1), since the three strong caps have the same template.

> **Definition (rim-rooted forest).** A *rim-rooted forest* of the strong-cap template is a set of interior edges of the template which, together with all vertices of the template, forms a forest with exactly three components, each containing exactly one of the three rim vertices $x, u, y$.

> **Rim-rooted forest lemma.** Let $C$ be a strong cap that is connected with respect to $T^*$. Then the cut interior edges of $C$, together with the vertices of $C$, form a forest with exactly three components, each containing exactly one of the three rim vertices of $C$.

*Proof.* The cut edges form a spanning tree $T$ of the vertex graph of the solid: they are the true edges not crossed by $T^*$; a cycle of cut edges would separate faces joined by $T^*$, and by Euler's formula there are $V - 1$ of them, where $V$ is the number of vertices of the solid. So the set $F_C$ of cut interior edges of $C$ is acyclic. Let $V_C, E_C, m_C$ be the numbers of vertices, edges and faces of $C$. The rim has 3 edges. Since $C$ is connected, $m_C - 1$ interior edges are glued, and Euler's formula for the disk, $V_C - E_C + m_C = 1$, gives
$$|F_C| = (E_C - 3) - (m_C - 1) = V_C - 3.$$
So $F_C$ has 3 components on the $V_C$ vertices of $C$. From an interior vertex, the path in $T$ to a vertex outside $C$ stays on interior edges of $C$ until it first meets a rim vertex; so every component contains a rim vertex, hence exactly one. ∎

So the cut interior edges of a connected strong cap form a rim-rooted forest of the template.

**Count (exact).** The strong-cap template has 2,247,851,612,225,363,333,449,728 rim-rooted forests: the determinant of the Laplacian of its vertex graph with the three rim rows and columns removed.

**Clauses and the cover (exact).** A *clause* is a condition on a rim-rooted forest, of one of two kinds:

- a *path clause* is a dual path in the template; a forest satisfies it if none of the edges crossed by the path is in the forest;
- a *leaf clause* is a condition on the cut edges around an interior vertex, of the same form as the leaf clauses of the other solids ([`proof.md`](proof.md)).

A *cover* is a finite list of clauses such that every rim-rooted forest satisfies at least one of them. The cover used here has 549 clauses: 349 path clauses and 200 leaf clauses. A CNF formula with 7,629 variables and 68,591 CNF clauses encodes "a rim-rooted forest that satisfies none of the 549 clauses"; it is unsatisfiable, with a DRAT proof checked by `drat-trim`. So every rim-rooted forest satisfies at least one clause. The cover is combinatorial and serves all three strong caps.

**Coordinates used for the checks.** In caps 0 and 1, the overlap checks use the actual coordinates of the cap in the solid: its shape is the template with $x$ moved to $x'$, and no move is undone.

In cap 2, the checks use the template shape near the stretched corner. The stretched corner $W$, written $x^+$, is moved back to
$$x^- = r_2 + (x^+ - r_2)/\lambda$$
on the segment $r_2 x^+$. The two faces at $x^+$ both contain $r_2$, so the two triangles with $x^-$ in place of $x^+$ lie inside the actual faces. The only interior edge at $x^+$ is $x^+ r_2$, which has the same line as $x^- r_2$, and the two smaller triangles lie on the same side of this line as the actual faces; so every hinge line is unchanged. Hence developing these triangles along glued interior edges gives the restriction of the development of the actual faces, and an overlap of the smaller triangles is an overlap of the actual faces. The checks below use these triangles, in the exact rational coordinates of the solid with $x^-$ computed exactly. Exact check: $\lambda > 1$, so $x^-$ lies on the segment $r_2 x^+$ strictly between its ends.

**Overlap for each clause.** On each of the three strong caps, every clause of the cover is checked to force an overlap.

- *Path clauses.* The faces of the path are laid out rigidly along the glued edges of the path, and two faces of the path have intersecting open interiors. This is checked with outward-rounded 3072-bit intervals by the *separating axis test*: two triangles have intersecting open interiors when, in both directions, for each directed edge of one triangle some vertex of the other lies strictly on its inner side.
- *Leaf clauses.* The relative displacement of two faces is bounded by a leading term plus an explicit error bound, as in [`proof.md`](proof.md); the inequality that forces their open interiors to intersect is checked for all forests satisfying the clause. The coordinates used here are taken in an orthonormal frame with origin at the image of $x$ (for cap 2, at $x^-$) and its first two axes in the plane through this point and the images of $u$ and $y$, with all coordinates divided by the distance from the origin to the image of $u$; they are computed at 6144 bits, and the inequalities are checked with outward-rounded 4096-bit intervals. The lemma behind this is the overlap lemma for leaves of [`proof.md`](proof.md) (lemmas 2 to 6 and theorem A; lemma 7 there concerns seed paths and is not used).
- *Result.* In each of the three strong caps, 349 of 349 path clauses and 200 of 200 leaf clauses pass.

Together: if a strong cap is connected, its cut interior edges form a rim-rooted forest, this forest satisfies some clause of the cover, and that clause forces two faces of the cap to overlap.

### 5.2 Local lemma 2: spanning trees of the weak cap

Local lemma 2 is checked on cap 3 with its actual coordinates ($y_1$ moved), with the guard $X U r_0$ attached along $XU$. Consider the local dual graph on 14 faces, the 13 faces of the cap and the guard; the guard is a leaf of it. If the cap is connected and $XU$ is in $T^*$, the glued edges contain a spanning tree of this local graph. There are 10,264 such spanning trees (matrix-tree count; also enumerated).

The weak-cap template comes with a fixed list of 186 dual paths (stored with it in `weak_cap/cap.json`); they are used on the triangulated cap together with the guard. Each path, when developed, has two end triangles, from distinct true faces or the guard, with intersecting open interiors; 104 of the 186 paths have the guard at one end. This is checked with outward-rounded 4096-bit intervals by the separating axis test. The smallest strict inequality is about $2^{-1439}$.

Each path requires a set of true edges (the edges it crosses). Among these sets, 54 are inclusion-minimal, and they suffice: enumerating all 10,264 spanning trees, every tree contains all edges of at least one of the 54 sets, hence all edges of some verified path. A spanning tree that contains all edges of a path places the end faces as in the development of that path. So every spanning tree, and hence every gluing tree in the situation of local lemma 2, gives an overlap.

## 6. Running the check

Needed: Python 3.11 or newer, `python-flint`, and `drat-trim` on the command path; `mpmath` is needed only for `design.py`. From the repository root:

```sh
make vertex132
```

This runs `python3 verify.py` in `vertex132/` and takes about 15 seconds on our machine. With `uv`, from `vertex132/`:

```sh
uv run --python 3.12 --with python-flint --with mpmath python verify.py
```

`verify.py` rebuilds the coordinates from `construction.json` and the two templates and compares them byte for byte with `solid.json.gz`; checks convexity, the caps and the seams (section 3.5); and checks both local lemmas (section 5).

Two further commands:

- `make vertex132-design`, which runs `python3 design.py`, checks the design (section 3.6); it is not part of the argument;
- `python3 construct.py solid.json` writes the coordinates and faces as JSON.

Output of `verify.py` (the three strong-cap lines may appear in another order, since they run in parallel):

```text
132 extreme vertices, 386 ridges, 252 triangular and 4 quadrilateral facets, 33020 strict support signs; four disks, six seams, one actual triangular weak guard.
Strong-cap three-root forest cover verified.
{"cell": 2, "inverse_extension": true, "paths": 349, "leaves": 200, "path_bits": 3072, "chart_bits": 6144, "fan_bits": 4096}
{"cell": 0, "inverse_extension": false, "paths": 349, "leaves": 200, "path_bits": 3072, "chart_bits": 6144, "fan_bits": 4096}
{"cell": 1, "inverse_extension": false, "paths": 349, "leaves": 200, "path_bits": 3072, "chart_bits": 6144, "fan_bits": 4096}
Verified the 349 paths and 200 fan clauses in all three strong caps.
{
  "source_sha256": "228a9ae468955c037834e85ccfd8f7b2f18e7b5b685053cb99f9493c590671a8",
  "weak": {
    "cell": 3,
    "guard_face": 0,
    "guard": [
      0,
      1,
      4
    ],
    "trees": 10264,
    "paths": 186,
    "minimal_paths": 54,
    "guard_paths": 104,
    "interval_bits": 4096,
    "minimum_margin_log2": -1439
  }
}
Verified all local conditions for the four-cap counting argument.
```

Reading the output:

- A `cell` is a cap placed in the solid, numbered as in section 3.1.
- `ridges` are true edges, `facets` are faces, `disks` are caps; `three-root forest` means rim-rooted forest; `fan clauses` are leaf clauses; the `weak guard` is the guard of section 3.3.
- Vertex numbers: 0 is $X$, 1 is $U$, 2 is $W$, 3 is $T$, 4 is $r_0$. So `"guard": [0, 1, 4]` is the face $X U r_0$, and `"guard_face": 0` is its number among the faces of the solid.
- In the strong-cap lines, `inverse_extension` says whether the stretch is undone (section 5.1: only in cap 2), `path_bits` is the interval precision of the path clauses, `chart_bits` the precision of the coordinates used for the leaf clauses, and `fan_bits` the interval precision of the leaf-clause inequalities (section 5.1). In the weak-cap entry, `trees`, `paths`, `minimal_paths` and `interval_bits` are the numbers of section 5.2, and `guard_paths` is the number of the 186 paths that have the guard at one end.
- `source_sha256` is the SHA-256 of the decompressed `solid.json.gz`.
- `minimum_margin_log2` is the base-2 logarithm of the smallest strict inequality of the weak-cap path checks (section 5.2).

## 7. Files

All paths are in [`vertex132/`](../vertex132/).

| Path | Contents |
|---|---|
| `construction.json` | The frame points, the moved corner $x'$ of caps 0 and 1 (`first`), the stretch factor $\lambda$ of cap 2, the factor $2^{96}$, the height vectors |
| `construct.py`, `vectors.py`, `geometry.py` | Building the solid from the construction and the two templates |
| `verify.py` | Convexity, caps and seams (section 3.5); runs `strong.py` and `weak.py` |
| `strong.py`, `chart.py` | Local lemma 1 (section 5.1: coordinates and overlaps) and the cover. `strong.py` uses `python/durer/certify.py` of this repository for the leaf-clause inequalities |
| `weak.py`, `trees.py` | Local lemma 2 (section 5.2) |
| `design.py`, `design_tools.py` | The design of the frame (section 3.6) |
| `solid.json.gz` | All 132 rational coordinates and the 256 faces, in the coordinates of the solid, with the faces of each cap |
| `strong_cap/` | The strong-cap template (`cap.json`, `topology.json`), the clauses (`paths.jsonl`, `leaves.jsonl`), the DRAT proof (`coverage.drat.gz`), `check.py` for the CNF, `hinges.py` for the development of paths |
| `weak_cap/` | The weak-cap template with its 186 paths (`cap.json`), `develop.py`, `tree_cover.py`, `verify_polygons.py` |

The files in `strong_cap/` and `weak_cap/` are the same as in `vertex141/`.

## 8. What is not done

- The lemmas have not been checked by a person: that a forest satisfying a path clause places the faces of the path as in its development, the overlap lemma for leaves of [`proof.md`](proof.md), the rim-rooted forest lemma, the reduction of cap 2 to the template shape (section 5.1), and the argument of section 4 (the gluing tree, the counting, the case analysis, the step from local to global).
- The code of the checker has not been read by a person.
- Only the height factor $2^{-528}$ is checked.
- We do not know whether a convex polyhedron with fewer than 132 vertices and no net exists.
