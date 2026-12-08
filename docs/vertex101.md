# A convex polyhedron with 101 vertices and no net

This page describes a convex polyhedron with 101 vertices and rational coordinates for which, by the proof draft below, every edge unfolding overlaps; its files are in [`vertex101/`](../vertex101/). Like the 132-vertex solid of [`vertex132.md`](vertex132.md), it is a tetrahedron whose four faces are replaced by caps of two kinds, but it has two strong caps and two weak caps instead of three and one (section 3.4). The strong caps use the strong-cap template of [`vertex132.md`](vertex132.md) and [`vertex118.md`](vertex118.md); the two weak caps use two new weak-cap templates. The other solids of the repository are described in the [README](../README.md), in [`proof.md`](proof.md), in [`vertex141.md`](vertex141.md), in [`vertex132.md`](vertex132.md) and in [`vertex118.md`](vertex118.md). This page gives the whole argument, except for the form of the leaf clauses and the overlap lemma behind them, for which it refers to [`proof.md`](proof.md).

> [!IMPORTANT]
> **Status: proof draft; the finite computation is complete.** All computer checks pass. The local lemmas, the overlap lemmas they use, and their application to this solid have not yet been checked by a person (section 8). The claim is made for one solid only.

## 1. Edge unfoldings and overlap

The claim of section 2 is about edge unfoldings of one convex polyhedron. The edges of the polyhedron are called *true edges*, to distinguish them from auxiliary edges used only in computation (section 5).

> **Definition (edge unfolding).** An *edge unfolding* of a convex polyhedron $P$ is obtained by cutting the surface of $P$ along some of its true edges (the *cut edges*), so that the faces of $P$ stay connected through the true edges not cut (the *glued edges*), and laying all faces of $P$ in the plane, each face by an isometry, so that for each glued edge the images of that edge in its two faces coincide and the two faces lie on opposite sides of it.

> **Definition (overlap).** An edge unfolding *overlaps* if two distinct faces have intersecting open interiors.

Contact of two faces along edges or at points does not count as an overlap. A polyhedron has a *net* if some edge unfolding of it does not overlap.

## 2. The claim

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates and 101 vertices such that every edge unfolding of it overlaps.

The claim is made for one solid, built in section 3. Its construction contains a *height factor* (section 3.5), which scales the heights of all cap templates and is fixed at $2^{-528}$; nothing is claimed for other values of the height factor.

Data of the solid:

- 101 vertices, all of them extreme points;
- 289 true edges;
- 190 faces: 182 triangles and 8 quadrilaterals;
- Euler's formula: $101 - 289 + 190 = 2$;
- all coordinates rational.

Comparison with the other solids. There, $s$ is the vertical squeeze factor of the solid; the 141-, 132-, 118- and 101-vertex solids have no such parameter and instead have the one fixed height factor.

| | Barish's solid | 168-vertex candidate | 141-vertex solid | 132-vertex solid | 118-vertex solid | 101-vertex solid |
|---|---|---|---|---|---|---|
| Vertices | 276 | 168 | 141 | 132 | 118 | 101 |
| Shape | tetrahedron with four equal caps | tetrahedron with four equal caps | five caps of two kinds on a frame of five vertices | four caps of two kinds on a tetrahedron | six caps of two kinds on a frame of six vertices | four caps of two kinds on a tetrahedron (section 3) |
| Faces | triangles | triangles | triangles and quadrilaterals | triangles and quadrilaterals | triangles and quadrilaterals | triangles and quadrilaterals |
| Range of the claim | every $0 < s \le 2^{-128}$ | every $0 < s \le 2^{-128}$ | the single height factor $2^{-528}$ | the single height factor $2^{-528}$ | the single height factor $2^{-528}$ | the single height factor $2^{-528}$ |

## 3. Construction

### 3.1 Frame and caps

The solid is assembled from four pieces of surface, the caps, placed on the four faces of a tetrahedron, the frame.

- The *frame* consists of the four points $A, B, C, D$ of the solid, the vertices of a tetrahedron $ABCD$.
- A *cap* is a disk made of faces of the solid. The boundary of a cap is its *rim*. The vertices of a cap not on its rim are its *interior vertices*, and the edges of a cap not on its rim are its *interior edges*.
- The surface of the solid is divided into four caps, numbered 0 to 3, one on each face of the tetrahedron: the rim of each cap is a face triangle of the tetrahedron. Two caps meet only along *seams*: the six true edges $AB, AC, AD, BC, BD, CD$ of the solid, the edges of the tetrahedron. Each seam lies between two different caps.

A *template* is the coordinates of a cap before it is placed in the solid. Caps are of two kinds, *strong* and *weak*. The two kinds differ in when they force an overlap (section 4.2): a strong cap whenever it unfolds in one piece, a weak cap when in addition its designated edge is glued. The two strong caps are placed copies of one template with one corner replaced (section 3.2); the two weak caps are placed copies of two different templates (section 3.3). In the table, the rim of each cap is given as a cycle along its edges, and the count of interior vertices excludes the rim vertices. The designated edges and the guards of the weak caps are defined in section 3.3.

| Cap | Kind | Rim | Interior vertices | Faces | Designated edge | Guard |
|---|---|---|---|---|---|---|
| 0 | strong | $A B D$ | 40 | 81 triangles | | |
| 1 | strong | $C D B$ | 40 | 81 triangles | | |
| 2 | weak | $A B C$ | 8 | 9 triangles, 4 quadrilaterals | $AB$ | $A B r_0$ |
| 3 | weak | $C D A$ | 9 | 11 triangles, 4 quadrilaterals | $CD$ | $C D r_1$ |

Vertex count: $4 + 2 \cdot 40 + 8 + 9 = 101$. Edge count: the caps have $120, 120, 20, 23$ interior edges, and with the six seams this gives $283 + 6 = 289$ true edges.

### 3.2 Strong caps

**Strong-cap template.** The strong-cap template is the 43-vertex template of the 132- and 118-vertex solids ([`vertex132.md`](vertex132.md), section 3.2): a disk with 43 vertices (the rim vertices $x, u, y$ and 40 interior vertices), 81 triangles, and 123 edges, of which 120 are interior. The rim vertex $x$ lies on exactly two triangles of the template, and they share one interior vertex, written $r$: the triangles are $x u r$ and $y x r$, and both contain the edge $x r$. In the coordinates of the template, $u = (1, 0, 0)$ and $y = (0, 1, 0)$.

Before placement, the corner $x$ is replaced by a rational point, in the coordinates of the template after the height factor is applied (section 3.5). All other vertices are kept, so this changes only the two triangles at $x$, which stay triangles. The two strong caps use two different points:

- in cap 0, $x$ is replaced by the frame point $A$;
- in cap 1, $x$ is replaced by a rational point $C'$, and the result is then turned by the half-turn $\rho$ of section 3.5.

After this, the rim $(x, u, y)$ is sent to

- $(A, B, D)$ for cap 0;
- $(C, D, B)$ for cap 1, where $C = \rho(C')$.

So both strong caps are, up to a motion of space, the template with heights scaled and one corner replaced; they differ only in the replaced corner. The image of $r$ in strong cap $i$ is written $r_i$. The image of the triangle $x u r$ is the triangle face $A B r_0$ in cap 0 and $C D r_1$ in cap 1; these two faces are the guards of section 3.3.

### 3.3 Weak caps, designated edges and guards

The two weak caps have rims $ABC$ and $CDA$, two very elongated triangles of different shape: $|BC|/|AB| \approx 6.16 \times 10^{-6}$ and $|DA|/|CD| \approx 1.62 \times 10^{5}$. Each weak cap is made from its own template.

**The 11-vertex weak-cap template (cap 2).** A disk with 11 vertices (three rim vertices $y_1, y_2, y_3$ and 8 interior vertices), 9 triangles and 4 quadrilaterals, and 23 edges, of which 20 are interior. It has the faces and vertex numbering of the weak-cap template of the 132- and 118-vertex solids ([`vertex118.md`](vertex118.md), section 3.3), with other rational coordinates: its rim is a thin triangle with $|y_2 y_3| / |y_1 y_2| \approx 6.16 \times 10^{-6}$. It is stored in [`short.json`](../vertex101/short.json).

**The 12-vertex weak-cap template (cap 3).** A disk with 12 vertices (three rim vertices $y_1, y_2, y_3$ and 9 interior vertices), 11 triangles and 4 quadrilaterals, and 26 edges, of which 23 are interior. It is not a copy of the 11-vertex template: it has one interior vertex more and different faces. Its rim is a long triangle with $|y_2 y_3| / |y_1 y_2| \approx 1.62 \times 10^{5}$. Its faces are, in the numbering of [`long.json`](../vertex101/long.json) where it is stored, the triangles $304$, $345$, $359$, $3\,10\,1$, $465$, $615$, $681$, $871$, $10\,11\,1$, $203$, $231$ and the quadrilaterals $3\,9\,11\,10$, $4017$, $4786$, $11\,9\,5\,1$; the quadrilateral $4017$ is the face of the cap on the designated edge $y_1 y_2$ (section 3.3).

In both templates the vertices $0, 1, 2$ are $y_1, y_2, y_3$. The rim $(y_1, y_2, y_3)$ is sent to

- $(A, B, C)$ for cap 2;
- $(C, D, A)$ for cap 3.

In some weak caps of the 132- and 118-vertex solids a vertex of the template is moved before placement (in the 118-vertex solid, caps 2 and 4); here no vertex of either weak-cap template is moved.

**Designated edges.** The *designated edge* of a weak cap is the image of the rim edge $y_1 y_2$ of its template: $AB$ for cap 2 and $CD$ for cap 3. These are two distinct seams, opposite edges of the tetrahedron.

**Guards.** The *guard* of a weak cap is the face of the solid on the other side of its designated edge:

- the guard of cap 2 is the triangle face $A B r_0$ of cap 0;
- the guard of cap 3 is the triangle face $C D r_1$ of cap 1.

So, as in the 132-vertex solid, each guard is a true face of the solid, here a triangle of a strong cap, and its third vertex ($r_0$, resp. $r_1$) is not a vertex of the weak cap. Local lemma 2 (section 4.2) is checked on each weak cap with its guard attached along the designated edge (section 5.2).

### 3.4 Relation to the other solids

The 132-vertex solid ([`vertex132.md`](vertex132.md)) has three strong caps with 40 interior vertices and one weak cap with 8 on a tetrahedron; its counting argument (its section 4.3) needs only one weak cap: if none of the three strong caps is connected with respect to $T^*$, then every seam is in $T^*$, in particular the designated edge of the weak cap. The 101-vertex solid replaces one strong cap by a second weak cap. Then the counting argument needs the two designated edges to be distinct seams (section 4.4), which holds since $AB \ne CD$. This saves $40 - 9 = 31$ vertices: $4 + 2 \cdot 40 + 8 + 9 = 101$ instead of $4 + 3 \cdot 40 + 8 = 132$.

The frame is not symmetric: the two strong caps use different replaced corners, $A$ and $C'$, and the two faces $ABC$ and $CDA$ of the tetrahedron on which the weak caps sit have very different shapes (section 3.3). This is why the two weak caps use two templates.

### 3.5 Placement and convexity

Each template is given by rational coordinates $(a, b, h)$, where $h$ is the height; the rim vertices have $h = 0$. The frame points $B = (1, 0, 0)$ and $D = (0, 1, 0)$ are fixed. Let $\rho$ be the half-turn about the line through the midpoint of $BD$ with direction $(1, 1, \eta)$, for a rational number $\eta$ recorded in the construction; $\rho$ exchanges $B$ and $D$. The point $C$ is $\rho(C')$.

A cap is placed in three steps:

1. the heights $h$ are multiplied by the height factor $2^{-528}$ (the same for all caps);
2. in the strong caps, the corner $x$ is replaced by $A$ (cap 0) or $C'$ (cap 1), as in section 3.2; the weak-cap templates are not changed;
3. cap 0 is placed by the identity map, since its rim is then already $(A, B, D)$; cap 1 is placed by $\rho$; each weak cap is placed by the rational affine map that sends the three rim vertices of its template to the prescribed frame points and sends the direction of $h$ to a fixed rational vector, the *height vector* of the cap.

The construction is recorded in [`recipe.json`](../vertex101/recipe.json): the point $A$, the point $C'$, the number $\eta$, and the two height vectors of caps 2 and 3. Together with the three templates, these rationals determine every vertex of the solid.

Convexity is checked exactly with rationals:

- every face is planar and is a strictly convex polygon;
- every vertex not on a face lies strictly on the inner side of the supporting plane of that face. These are 18,612 strict sign checks ($= 101 \cdot 190 - 3 \cdot 182 - 4 \cdot 8$).

Also checked: each vertex is an extreme point (it lies on three faces with linearly independent normals); each true edge lies on exactly two faces, with opposite orientations, and Euler's formula holds; each of the four caps is a disk whose boundary consists of the three edges of its rim; the edges between different caps are exactly the six seams of section 3.1; the designated edges $AB$ and $CD$ are distinct seams, and the face across each of them is the guard of section 3.3, a triangle whose third vertex is not in the weak cap. Hence the listed faces are the faces of a closed convex polyhedron with these 101 vertices. Two faces that share an edge do not lie in one plane, since the vertex of one of them off that edge lies strictly inside the supporting plane of the other.

### 3.6 Remark on the design

The argument of section 4 uses only the resulting rational coordinates. As a guide to the shapes: the frame is very far from regular. With $|BD| = \sqrt 2$, the edges $AB$, $AC$, $AD$ have length about $1.95 \times 10^{9}$, and $BC$, $CD$ about $1.2 \times 10^{4}$. This page does not describe how the rationals of `recipe.json` and the coordinates of the two weak-cap templates were found.

## 4. Why every edge unfolding overlaps

The argument has two parts. Two local lemmas, one for each kind of cap, say that a cap that unfolds in one piece produces an overlap; for a weak cap, its designated edge must also be glued. A counting argument over the six seams then shows that in every edge unfolding some cap satisfies the hypothesis of its local lemma.

### 4.1 Gluing tree and connected caps

Fix an edge unfolding of the solid. Its glued edges form a connected graph on the 190 faces, the *dual graph* of the glued edges, in which two faces are joined when they share a glued edge.

> **Definition (gluing tree).** A *gluing tree* $T^*$ of the edge unfolding is a spanning tree of the dual graph of its glued edges (a dual spanning tree).

$T^*$ has 189 edges. The edges of $T^*$ alone fix the placement of every face up to a motion of the plane, so an overlap found along $T^*$ is an overlap of the unfolding. From here on, an edge is called *glued* if it is in $T^*$ and *cut* otherwise.

> **Definition (connected cap).** A cap is *connected* with respect to $T^*$ if its faces are connected using only interior edges of the cap that belong to $T^*$.

### 4.2 The two local lemmas

> **Local lemma 1 (strong caps).** If cap 0 or cap 1 is connected, then two of its faces overlap.

> **Local lemma 2 (weak caps).** If a weak cap is connected and its designated edge is in $T^*$, then two faces of the cap overlap, or a face of the cap overlaps its guard ($A B r_0$ for cap 2, $C D r_1$ for cap 3).

Both lemmas are checked by computer on a single cap (section 5); section 4.5 explains why such a check gives an overlap of the whole unfolding.

### 4.3 Counting

> **Counting lemma.** Let $k$ be the number of seams not in $T^*$. Then at least $k + 1$ caps are connected.

*Proof.* Remove the $6 - k$ seams in $T^*$ from $T^*$. What remains is a forest with $189 - (6 - k) = 183 + k$ edges on 190 faces, so it has $190 - (183 + k) = 7 - k$ components. No remaining edge joins two different caps, so each component lies in one cap. Each cap gives at least one component, and a cap that is not connected gives at least two. If $c$ caps are not connected, then $4 + c \le 7 - k$, so $c \le 3 - k$, and at least $4 - (3 - k) = k + 1$ caps are connected. ∎

Since $c \ge 0$, this also shows $k \le 3$.

### 4.4 Case analysis

If a strong cap is connected, local lemma 1 gives an overlap.

Otherwise, by the counting lemma, at least $k + 1$ weak caps are connected. Their designated edges are distinct seams ($AB \ne CD$), and only $k$ seams are not in $T^*$; so at most $k$ connected weak caps have their designated edge cut, and the designated edge of at least one connected weak cap is in $T^*$. Local lemma 2 gives an overlap.

### 4.5 From local to global

The local lemmas are checked on a cap in isolation; for local lemma 2, the guard is attached to the cap along the designated edge. The restriction of the global placement to a connected cap is congruent to the local development along the same tree edges, since each glued edge has its two faces on opposite sides and the faces are non-degenerate convex polygons.

For local lemma 2: when the designated edge is in $T^*$, the guard, which is a face of the solid, is placed across it from the cap, which is where it lies in the local development.

So an intersection of open interiors found locally is present in the unfolding.

## 5. Checking the local lemmas

**Triangulation.** For computation, the quadrilateral faces, all in the weak caps, are split into triangles by a diagonal from their first vertex as listed in the template. The auxiliary diagonals are always glued and are not edges of the polyhedron; the counts of sections 2 to 4 do not include them. Two triangles of the same true face are never used as the overlapping pair. An intersection of the open interiors of triangles of two distinct true faces is an intersection of the open interiors of those faces.

### 5.1 Local lemma 1: rim-rooted forests and the cover

The check of local lemma 1 turns the connectivity of a strong cap into a combinatorial object on the strong-cap template, the rim-rooted forest, and covers all such forests by finitely many conditions, each of which forces an overlap. The forests, the clauses and the cover are those of the 132- and 118-vertex solids ([`vertex132.md`](vertex132.md), section 5.1), since the two strong caps have the same template; only the coordinates on which the overlaps are checked are new. Both strong caps consist of triangles only, so no restriction of a face is needed (unlike in the 118-vertex solid).

> **Definition (rim-rooted forest).** A *rim-rooted forest* of the strong-cap template is a set of interior edges of the template which, together with all vertices of the template, forms a forest with exactly three components, each containing exactly one of the three rim vertices $x, u, y$.

> **Rim-rooted forest lemma.** Let $C$ be a strong cap that is connected with respect to $T^*$. Then the cut interior edges of $C$, together with the vertices of $C$, form a forest with exactly three components, each containing exactly one of the three rim vertices of $C$.

*Proof.* Since $T^*$ is a tree and $C$ is connected, the glued interior edges of $C$ form a spanning tree of the dual graph of $C$. Regard $C$ as a plane graph with one outer face. Adding to this tree the dual edge of one rim edge, which joins the outer face, gives a spanning tree of the dual graph of the plane graph. By planar duality, the edges not crossed by this dual spanning tree, namely the cut interior edges and the other two rim edges, form a spanning tree of the vertex graph of $C$. The two remaining rim edges form a path through the three rim vertices; removing them from this spanning tree leaves a forest with three components, each containing exactly one rim vertex. ∎

So the cut interior edges of a connected strong cap form a rim-rooted forest of the template.

**Count (exact).** The strong-cap template has 2,247,851,612,225,363,333,449,728 rim-rooted forests: the determinant of the Laplacian of its vertex graph with the three rim rows and columns removed. This number is checked again here.

**Clauses and the cover (exact).** A *clause* is a condition on a rim-rooted forest, of one of two kinds:

- a *path clause* is a dual path in the template, that is, a sequence of faces in which consecutive faces share an interior edge; a forest satisfies it if none of the edges crossed by the path is in the forest;
- a *leaf clause* is a condition on the cut edges around an interior vertex, of the same form as the leaf clauses of the other solids ([`proof.md`](proof.md)); we also call it a *fan*.

The cover is the one of [`vertex132.md`](vertex132.md): 549 clauses, 349 path clauses and 200 leaf clauses, and every rim-rooted forest satisfies at least one of them. This is shown by a DRAT proof that the CNF formula encoding "a rim-rooted forest that satisfies none of the 549 clauses" is unsatisfiable, checked by `drat-trim`; the same proof serves both strong caps.

**Coordinates used for the checks.** In caps 0 and 1, the overlap checks use the actual rational coordinates of the cap in the solid: the shape is the template with heights scaled and $x$ replaced by $A$ (cap 0) or $C'$ (cap 1), turned by $\rho$ in cap 1. Before the checks, the faces of each cap in the solid are compared with the faces of the template, vertex by vertex.

**Overlap for each clause.** On each of the two strong caps, every clause of the cover is checked to force an overlap.

- *Path clauses.* The faces of the path are laid out rigidly along the glued edges of the path, and two faces of the path have intersecting open interiors. This is checked with outward-rounded 3072-bit intervals by the *separating axis test*: two triangles have intersecting open interiors when, in both directions, for each directed edge of one triangle some vertex of the other lies strictly on its inner side.
- *Leaf clauses.* The relative displacement of two faces is bounded by a leading term plus an explicit error bound, and the inequality that forces their open interiors to intersect is checked for all forests satisfying the clause, by the same certificate checker as for the other solids. The argument behind this is lemmas 2 to 6 and theorem A of [`proof.md`](proof.md) (lemma 7 there concerns seed paths and is not used). The data are as follows.
  - *Plan.* The coordinates are taken in an orthonormal frame with origin at the image of $x$ ($A$ in cap 0, $C$ in cap 1), first axis towards the image of $u$ ($B$, resp. $D$) and third axis normal to the plane of the rim, with all coordinates divided by the distance from the origin to the image of $u$. They are computed at 6144 bits. It is checked that every face is counterclockwise with positive area in the plan, that every interior vertex projects strictly inside the rim triangle, and that the polygon of gradients around each interior vertex is strictly convex, the hypothesis of lemma 2 of [`proof.md`](proof.md).
  - *Scale.* The heights of the plan are written as $2^{-512} H$ with $H = 2^{512} \times$ (normalized height), and the certificate is checked for every $s$ with $0 < s \le s_0 = 2^{-512}$, where the heights are $s H$; the actual cap is the case $s = s_0$. It is checked that $\varepsilon_0 \le 1/2$, as lemmas 3 and 5 require. The bound $\Phi = 544\varepsilon$ of lemma 3 is still valid, since a cap has 81 faces and so at most 80 steps, and $4 \cdot 80 \le 544$.
  - *Enclosures.* The quantities that the checker takes from the cap are replaced by one-sided rational enclosures computed from the 6144-bit coordinates: the angle-deficit coefficients $c_u$ of lemma 2 by upper bounds (the checker uses them only in upper error bounds), the coefficients used in the signed leading term by intervals, twice the face areas by lower bounds, and the largest squared gradient norm by an upper bound.
  - The inequalities are checked with outward-rounded 4096-bit intervals.
- *Result.* In each of the two strong caps, 349 of 349 path clauses and 200 of 200 leaf clauses pass.

Together: if a strong cap is connected, its cut interior edges form a rim-rooted forest, this forest satisfies some clause of the cover, and that clause forces two faces of the cap to overlap.

### 5.2 Local lemma 2: spanning trees of a weak cap

Local lemma 2 is checked on each of the two weak caps with its actual coordinates in the solid, with its guard attached along the designated edge. The *local dual graph* of a weak cap has as nodes the faces of the cap and the guard, two of them joined when they share a true edge. The guard shares only the designated edge with the cap (checked), so it is a leaf of this graph.

If the cap is connected and its designated edge is in $T^*$, then the glued interior edges of the cap form a spanning tree of the dual graph of the cap (they are acyclic, since $T^*$ is a tree), and adding the designated edge gives a spanning tree of the local dual graph. The numbers of these spanning trees are:

| Cap | Nodes of the local dual graph | Spanning trees | Paths used |
|---|---|---|---|
| 2 | 14 (13 faces and the guard) | 10,264 | 75 |
| 3 | 16 (15 faces and the guard) | 52,811 | 180 |

Each count is computed by the matrix-tree theorem and agrees with the count of a decision diagram of all spanning trees, which is used for the cover below.

**Paths.** The paths are stored in [`weak-certificate.json`](../vertex101/weak-certificate.json), 75 for cap 2 and 180 for cap 3. A path is a sequence of distinct triangles of the triangulated cap together with the guard, in which consecutive triangles share an edge. For each path it is checked that its two end triangles belong to different faces (two distinct true faces of the cap, or a face of the cap and the guard), and that, when the triangles of the path are developed along the shared edges, the two end triangles have intersecting open interiors. This is checked with outward-rounded 4096-bit intervals by the separating axis test of section 5.1.

**Cover.** Each path requires a set of true edges, the edges it crosses; it does not require the auxiliary diagonals, which are always glued. For each verified path, the spanning trees that contain all edges of its set are removed from the decision diagram; after all paths of the cap, no spanning tree is left. So every spanning tree of the local dual graph contains all true edges crossed by some verified path. A spanning tree that contains these edges places the faces of that path as in the development of the path, so its two end faces overlap. Hence every spanning tree, and so every gluing tree in the situation of local lemma 2, gives an overlap.

## 6. Running the check

Needed: Python 3.11 or newer, `python-flint`, and `drat-trim` on the command path. From the repository root:

```sh
make vertex101
```

This runs `vertex101/verify.py` and takes about 15 to 20 seconds on our machine. The Python interpreter is set by the variable `PY101`; with `uv`:

```sh
make vertex101 PY101="uv run --python 3.12 --with python-flint python"
```

The checks are assertions, so Python must not be run with `-O`; `verify.py` refuses to run in that case. Any failed check stops the script with an error.

[`construct.py`](../vertex101/construct.py) rebuilds the solid from [`recipe.json`](../vertex101/recipe.json), the two weak-cap templates [`short.json`](../vertex101/short.json) and [`long.json`](../vertex101/long.json), and the strong-cap template [`strong_cap/cap.json`](../vertex101/strong_cap/cap.json), and checks that the rational coordinates, the oriented faces, the faces and vertices of each cap and the vertex names all equal those stored in [`solid.json.gz`](../vertex101/solid.json.gz). It prints one line saying that they agree for the 101 vertices; given a file name, it also writes the rebuilt solid there as JSON.

[`verify.py`](../vertex101/verify.py) first rebuilds the solid with `construct.py` and checks that it equals the decompressed `solid.json.gz` byte for byte; then it reads the solid and prints, in order:

1. one line saying that the solid is rebuilt exactly from `recipe.json` and the three templates;
2. one line with the counts of section 3.5: 101 extreme vertices, 289 true edges, 182 triangular and 8 quadrilateral faces, 18,612 strict sign checks, four caps, six seams, and distinct guards on $AB$ and $CD$;
3. one line saying that the cover of the rim-rooted forests was verified with `drat-trim` (section 5.1);
4. one line of JSON for each strong cap, cap 0 first, with the cap number, its rim, the SHA-256 of the decompressed `solid.json.gz`, the numbers of path and leaf clauses, the lists of failed path and leaf clauses (both empty), and the precisions of section 5.1, followed by one line saying that the path and leaf clauses of both strong caps are verified;
5. one line of JSON for each weak cap, with the cap number, its designated edge, the face of the cap and the guard on that edge, the strong cap that contains the guard, the third vertex of the guard, the numbers of paths and spanning trees of section 5.2, the number of spanning trees left uncovered (0), the interval precision, and, as information only, the base-2 logarithm (rounded down) of the smallest overlap margin among the paths;
6. a last line saying that all local conditions of the counting argument are verified.

Reading the output:

- A `cell` is a cap placed in the solid, numbered as in section 3.1.
- `ridges` are true edges, `facets` are faces, `disks` are caps; `three-root forest` means rim-rooted forest; `fans` are leaf clauses; `seam` in a weak-cap line is the designated edge.
- Vertex numbers: 0 is $A$, 1 is $B$, 2 is $C$, 3 is $D$, 4 is $r_0$, 44 is $r_1$. So the designated edge `[0, 1]` is $AB$ and `[2, 3]` is $CD$, and the third vertex of the guard is 4 for cap 2 and 44 for cap 3.
- `path_bits` is the interval precision of the path clauses, `chart_bits` the precision of the coordinates used for the leaf clauses, `fan_bits` the interval precision of the leaf-clause inequalities, and `fan_scale_exponent` the exponent $-512$ of the heights (section 5.1).

[`viewer.html`](../vertex101/viewer.html) is a page to turn the solid around (open it in a browser). Its schematic view spreads out the vertices inside each face of a regular tetrahedron and draws the true faces and edges of each cap; the quadrilaterals can be highlighted. Its other view projects the actual rational coordinates at one common scale; rounded to floating point for display, the 101 vertices fall on only 85 distinct points. The viewer is not part of the argument.

## 7. Files

All paths are in [`vertex101/`](../vertex101/).

| Path | Contents |
|---|---|
| `recipe.json` | The points $A$ and $C'$, the number $\eta$ of the half-turn axis, and the height vectors of caps 2 and 3 (section 3.5) |
| `short.json` | The 11-vertex weak-cap template of cap 2 |
| `long.json` | The 12-vertex weak-cap template of cap 3 |
| `construct.py` | Rebuilding the solid and comparing it with `solid.json.gz` (section 6) |
| `verify.py` | The rebuild, convexity, caps, seams, designated edges and guards (section 3.5); runs the checks of both local lemmas (section 5) |
| `strong.py`, `chart.py` | The check of the path and leaf clauses of a strong cap on the actual coordinates, and the cover of the rim-rooted forests with `drat-trim` (section 5.1) |
| `strong_cap/` | The strong-cap template (`cap.json`, `topology.json`), its path and leaf clauses (`paths.jsonl`, `leaves.jsonl`), the cover as a DRAT proof (`coverage.drat.gz`) and the scripts that read them; the same files as in `vertex118/strong_cap/` |
| `weak.py`, `weak_cap/` | The check of section 5.2: the spanning trees of the local dual graph of a weak cap with its guard, and the overlaps of the certificate paths. `weak.py` uses only the functions `fan_triangulation` and `Develop` of `weak_cap/verify_polygons.py` and `weak_cap/develop.py`, and `tree_count`, `EdgeFamilies` and `edge_order` of `weak_cap/tree_cover.py`; their command-line entry points are not used |
| `solid.json.gz` | All 101 rational coordinates and the 190 faces, in the coordinates of the solid, with the faces and vertices of each cap |
| `weak-certificate.json` | The paths of section 5.2 for caps 2 and 3, with the SHA-256 of the solid and of each weak-cap template |
| `viewer.html` | The page to turn the solid around (section 6) |

In `short.json` and `long.json`, the last point and the last face describe a guard triangle on the edge $y_1 y_2$; they are not part of the cap. `construct.py` drops them, and the check of section 5.2 uses the actual guard of the solid instead.

## 8. What is not done

- The local lemmas and their application to this solid have not yet been checked by a person: that a forest satisfying a path clause places the faces of the path as in its development, the overlap lemma for leaves of [`proof.md`](proof.md) with its error estimate for the fans, the rim-rooted forest lemma, the reduction of local lemma 2 to the spanning trees of the local dual graph and the use of the guards (sections 4.5 and 5.2), and the argument of section 4 (the gluing tree, the counting, the case analysis, the step from local to global).
- The code in `vertex101/` has not been read by a person.
- `drat-trim` is trusted for the cover of the rim-rooted forests, and the CNF encoding of "a rim-rooted forest that satisfies none of the clauses" in `strong_cap/check.py` has not been checked by a person.
- In the leaf clauses, the replacement of the exact quantities of [`proof.md`](proof.md) by the one-sided enclosures of section 5.1 (in `chart.py`) has not been checked by a person.
- Only the height factor $2^{-528}$ is checked.
- When this page was written we did not know whether a convex polyhedron with fewer than 101 vertices and no net exists. Added on 2026-12-08: see [`vertex100.md`](vertex100.md) (100 vertices) and [`vertex70.md`](vertex70.md) (70 vertices, with the caps of E. D. Demaine).
