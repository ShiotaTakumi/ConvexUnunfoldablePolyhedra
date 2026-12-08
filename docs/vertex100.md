# A convex polyhedron with 100 vertices and no net

This page describes a convex polyhedron with 100 vertices and rational coordinates for which, by the proof draft below, every edge unfolding overlaps; its files are in [`vertex100/`](../vertex100/). Like the 101-vertex solid of [`vertex101.md`](vertex101.md), it is a tetrahedron whose four faces are replaced by two strong caps and two weak caps, but the caps are arranged differently: here the two weak caps share the shortest edge of the tetrahedron, and both have 8 interior vertices (section 3.4). The strong caps use the strong-cap template of [`vertex132.md`](vertex132.md), [`vertex118.md`](vertex118.md) and [`vertex101.md`](vertex101.md) with a new list of clauses; the two weak caps use one new weak-cap template. The other solids of the repository are described in the [README](../README.md), in [`proof.md`](proof.md), in [`vertex141.md`](vertex141.md), in [`vertex132.md`](vertex132.md), in [`vertex118.md`](vertex118.md) and in [`vertex101.md`](vertex101.md). This page gives the whole argument, except for the form of the leaf clauses and the overlap lemma behind them, for which it refers to [`proof.md`](proof.md). The argument is the one of [`vertex101.md`](vertex101.md); what is new is the solid, the clauses of its strong caps, the way their cover is counted (section 5.1), and a second check of the weak caps (section 5.3).

> [!IMPORTANT]
> **Status: proof draft; the finite computation is complete.** All computer checks pass. The local lemmas, the overlap lemmas they use, and their application to this solid have not yet been checked by a person (section 8). The claim is made for one solid only.

## 1. Edge unfoldings and overlap

The claim of section 2 is about edge unfoldings of one convex polyhedron. All faces of this polyhedron are triangles.

> **Definition (edge unfolding).** An *edge unfolding* of a convex polyhedron $P$ is obtained by cutting the surface of $P$ along some of its edges (the *cut edges*), so that the faces of $P$ stay connected through the edges not cut (the *glued edges*), and laying all faces of $P$ in the plane, each face by an isometry, so that for each glued edge the images of that edge in its two faces coincide and the two faces lie on opposite sides of it.

> **Definition (overlap).** An edge unfolding *overlaps* if two distinct faces have intersecting open interiors.

Contact of two faces along edges or at points does not count as an overlap. A polyhedron has a *net* if some edge unfolding of it does not overlap.

## 2. The claim

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates and 100 vertices such that every edge unfolding of it overlaps.

The claim is made for one solid, built in section 3. Its construction contains a *height factor* (section 3.5), which scales the heights of all cap templates and is fixed at $2^{-528}$; nothing is claimed for other values of the height factor.

Data of the solid:

- 100 vertices, all of them extreme points;
- 294 edges;
- 196 faces, all triangles;
- Euler's formula: $100 - 294 + 196 = 2$;
- all coordinates rational;
- the solid is mapped to itself by a half-turn (section 3.5).

Comparison with the 101-vertex solid:

| | 101-vertex solid | 100-vertex solid |
|---|---|---|
| Vertices, edges, faces | 101, 289, 190 | 100, 294, 196 |
| Faces | 182 triangles and 8 quadrilaterals | 196 triangles |
| Strong caps (40 interior vertices) | on the faces $ABD$ and $CDB$; they share the edge $BD$ | on the faces $ABC$ and $CDA$; they share the edge $AC$ |
| Weak caps | on $ABC$ (8 interior vertices) and $CDA$ (9); they share the edge $AC$ | on $ABD$ and $CDB$ (8 interior vertices each); they share the edge $BD$ |
| Clauses of a strong cap | 349 paths and 200 leaves | 247 paths and 338 leaves |
| Cover of the rim-rooted forests | DRAT proof checked by `drat-trim` | exact count with a ZDD |
| Range of the claim | the single height factor $2^{-528}$ | the single height factor $2^{-528}$ |

## 3. Construction

### 3.1 Frame and caps

The solid is assembled from four pieces of surface, the caps, placed on the four faces of a tetrahedron, the frame.

- The *frame* consists of the four points $A, B, C, D$ of the solid, the vertices of a tetrahedron $ABCD$.
- A *cap* is a disk made of faces of the solid. The boundary of a cap is its *rim*. The vertices of a cap not on its rim are its *interior vertices*, and the edges of a cap not on its rim are its *interior edges*.
- The surface of the solid is divided into four caps, numbered 0 to 3, one on each face of the tetrahedron: the rim of each cap is a face triangle of the tetrahedron. Two caps meet only along *seams*: the six edges $AB, AC, AD, BC, BD, CD$ of the solid, the edges of the tetrahedron. Each seam lies between two different caps.

A *template* is the coordinates of a cap before it is placed in the solid. Caps are of two kinds, *strong* and *weak*. The two kinds differ in when they force an overlap (section 4.2): a strong cap whenever it unfolds in one piece, a weak cap when in addition its designated edge is glued. The two strong caps are placed copies of one template with one corner replaced (section 3.2); the two weak caps are placed copies of one template (section 3.3). In the table, the rim of each cap is given as a cycle along its edges, and the count of interior vertices excludes the rim vertices. The designated edges and the guards of the weak caps are defined in section 3.3.

| Cap | Kind | Rim | Interior vertices | Faces | Designated edge | Guard |
|---|---|---|---|---|---|---|
| 0 | strong | $A B C$ | 40 | 81 triangles | | |
| 1 | strong | $C D A$ | 40 | 81 triangles | | |
| 2 | weak | $A B D$ | 8 | 17 triangles | $AB$ | $A B r_0$ |
| 3 | weak | $C D B$ | 8 | 17 triangles | $CD$ | $C D r_1$ |

Vertex count: $4 + 2 \cdot 40 + 2 \cdot 8 = 100$. Edge count: the caps have $120, 120, 24, 24$ interior edges, and with the six seams this gives $288 + 6 = 294$ edges.

### 3.2 Strong caps

**Strong-cap template.** The strong-cap template is the 43-vertex template of the 132-, 118- and 101-vertex solids ([`vertex132.md`](vertex132.md), section 3.2): a disk with 43 vertices (the rim vertices $x, u, y$ and 40 interior vertices), 81 triangles, and 123 edges, of which 120 are interior. The rim vertex $x$ lies on exactly two triangles of the template, and they share one interior vertex, written $r$: the triangles are $x u r$ and $y x r$, and both contain the edge $x r$. In the coordinates of the template, $u = (1, 0, 0)$ and $y = (0, 1, 0)$.

Before placement, the corner $x$ is replaced by the rational point $A$, in the coordinates of the template after the height factor is applied (section 3.5). All other vertices are kept, so this changes only the two triangles at $x$, which stay triangles. The result is cap 0; cap 1 is its image under the half-turn $\rho$ of section 3.5. The rim $(x, u, y)$ is sent to

- $(A, B, C)$ for cap 0;
- $(C, D, A)$ for cap 1.

So both strong caps are, up to a motion of space, the same surface: the template with heights scaled and one corner replaced. The angle of the rim triangle $ABC$ at $B$ is about $132.0000^\circ$, and its angles at $A$ and $C$ are about $24.0010^\circ$ and $23.9990^\circ$ (double precision). The image of $r$ in strong cap $i$ is written $r_i$. The image of the triangle $x u r$ is the triangle face $A B r_0$ in cap 0 and $C D r_1$ in cap 1; these two faces are the guards of section 3.3.

### 3.3 Weak caps, designated edges and guards

The two weak caps have rims $ABD$ and $CDB$, two congruent thin triangles: $|BD| / |AB| \approx 8.79 \times 10^{-5}$, and the angle of $ABD$ at $B$ is about $155.1860^\circ$. Both are made from one template.

**The weak-cap template.** A disk with 11 vertices (three rim vertices $y_1, y_2, y_3$ and 8 interior vertices), 17 triangles, and 27 edges, of which 24 are interior. It has the 11 vertices of the weak-cap template of the 132- and 118-vertex solids ([`vertex118.md`](vertex118.md), section 3.3), with the same names and other rational coordinates; its faces are the faces of that template with each of the four quadrilaterals divided into two triangles by a diagonal. It is stored in [`recipe.json`](../vertex100/recipe.json) (`weak_points`, `weak_faces`, `weak_names`). In the coordinates of the template, $y_1 = (1, 0, 0)$ and $y_2 = (0, 0, 0)$.

The vertices $0, 1, 2$ of the template are $y_1, y_2, y_3$. The rim $(y_1, y_2, y_3)$ is sent to

- $(A, B, D)$ for cap 2;
- $(C, D, B)$ for cap 3, which is the image of cap 2 under $\rho$.

No vertex of the template is moved before placement.

**Designated edges.** The *designated edge* of a weak cap is the image of the rim edge $y_1 y_2$ of its template: $AB$ for cap 2 and $CD$ for cap 3. These are two distinct seams, opposite edges of the tetrahedron.

**Guards.** The *guard* of a weak cap is the face of the solid on the other side of its designated edge:

- the guard of cap 2 is the triangle face $A B r_0$ of cap 0;
- the guard of cap 3 is the triangle face $C D r_1$ of cap 1.

So, as in the 101-vertex solid, each guard is a face of the solid, a triangle of a strong cap, and its third vertex ($r_0$, resp. $r_1$) is not a vertex of the weak cap. Local lemma 2 (section 4.2) is checked on each weak cap with its guard attached along the designated edge (section 5.2).

### 3.4 Relation to the 101-vertex solid

The 101-vertex solid ([`vertex101.md`](vertex101.md)) also has two strong caps with 40 interior vertices and two weak caps on a tetrahedron, and the counting argument is the same (section 4). There the two strong caps share the edge $BD$ and the two weak caps share the edge $AC$; the rims of the two weak caps have very different shapes, and the second weak cap needs a template with 9 interior vertices.

Here the caps are arranged the other way round: the two strong caps share the long edge $AC$, and the two weak caps share the very short edge $BD$. The half-turn $\rho$ exchanges the two strong caps and the two weak caps, so both weak caps are placed copies of one template with 8 interior vertices. This gives $4 + 2 \cdot 40 + 2 \cdot 8 = 100$ vertices instead of $4 + 2 \cdot 40 + 8 + 9 = 101$.

The price is in the shapes. The rim of a weak cap must have an angle of about $155^\circ$ at the end $B$ of its designated edge, where the rims of the weak caps of the 132-, 118- and 101-vertex solids have between about $139^\circ$ and $151^\circ$ at the corresponding vertex; and the rim of a strong cap must have an angle of about $132^\circ$ at $u$. Section 3.6 says how the two templates were adapted.

### 3.5 Placement and convexity

Each template is given by rational coordinates $(a, b, h)$, where $h$ is the height; the rim vertices have $h = 0$. The frame points $B = (1, 0, 0)$ and $C = (0, 1, 0)$ are the rim vertices $u$ and $y$ of the strong-cap template. The frame point $A$ is a rational point of the plane $h = 0$. Let $\rho$ be the half-turn about the line through the midpoint of $AC$ with direction $(-(A - C)_2, (A - C)_1, \eta)$, where $(A - C)_1$ and $(A - C)_2$ are the first two coordinates of $A - C$ and $\eta$ is a rational number recorded in the construction. This direction is orthogonal to $AC$, so $\rho$ exchanges $A$ and $C$. The point $D$ is $\rho(B)$.

A cap is placed in three steps:

1. the heights $h$ are multiplied by the height factor $2^{-528}$ (the same for all caps);
2. in the strong-cap template, the corner $x$ is replaced by $A$, as in section 3.2; the weak-cap template is not changed;
3. cap 0 is placed by the identity map, since its rim is then already $(A, B, C)$; cap 2 is placed by the rational affine map that sends the three rim vertices of the weak-cap template to $A, B, D$ and sends the direction of $h$ to a fixed rational vector, the *height vector* of the cap; caps 1 and 3 are the images of caps 0 and 2 under $\rho$.

Since $\rho$ exchanges $A$ with $C$ and $B$ with $D$, it maps the solid to itself.

The construction is recorded in [`recipe.json`](../vertex100/recipe.json): the point $A$ (`strong_x`), the number $\eta$ (`axis_tilt`), the weak-cap template, and the height vector of cap 2 (`weak_column`). Together with the strong-cap template, these rationals determine every vertex of the solid. The three numbers in degrees in `recipe.json` record the design of section 3.6 and are not read by the construction.

Convexity is checked exactly with rationals:

- every face is a non-degenerate triangle;
- every vertex not on a face lies strictly on the inner side of the supporting plane of that face. These are 19,012 strict sign checks ($= 100 \cdot 196 - 3 \cdot 196$).

Also checked: each vertex is an extreme point (it lies on three faces with linearly independent normals); each edge lies on exactly two faces, with opposite orientations, and Euler's formula holds; each of the four caps is a disk whose boundary consists of the three edges of its rim; the edges between different caps are exactly the six seams of section 3.1; the designated edges $AB$ and $CD$ are distinct seams, and the face across each of them is the guard of section 3.3, a triangle whose third vertex is not in the weak cap. Hence the listed faces are the faces of a closed convex polyhedron with these 100 vertices. Two faces that share an edge do not lie in one plane, since the vertex of one of them off that edge lies strictly inside the supporting plane of the other.

### 3.6 Remark on the design

The argument of section 4 uses only the resulting rational coordinates. This section says how they were chosen; it is not part of the argument. The numbers below are in double precision, and [`design.py`](../vertex100/design.py) prints them.

**The frame.** The frame is a thin, almost flat tetrahedron. Its edges have lengths $|AB| = |CD| \approx 1.4141$, $|AD| = |BC| = \sqrt 2$, $|AC| \approx 2.5838$ and $|BD| \approx 1.243 \times 10^{-4}$. Its dihedral angles are about $0.0014^\circ$ at $AC$, $15.64^\circ$ at $AB$ and $CD$, $28.51^\circ$ at $BD$ and $164.4^\circ$ at $AD$ and $BC$. The two strong caps lie on the two large faces on either side of $AC$. At $B$ the face angles are $132.0000^\circ$ (strong cap 0), $155.1860^\circ$ (weak cap 2) and $24.8118^\circ$ (weak cap 3, at the far end of its short edge), with sum $311.9979^\circ$. The point $A$ was chosen so that the angle of $ABC$ at $B$ is $132^\circ$, and then $|AB|$ and $\eta$ were solved, with rounded rationals, so that the triangle $ABD$ is similar to the rim of the weak-cap template; `design.py` checks that it is, up to a relative error $2^{-200}$. The height vector of cap 2 was taken orthogonal to the plane $ABD$, pointing out of the tetrahedron, with the length of $AB$, and then rounded to rationals; `design.py` checks that it is orthogonal to that plane up to a relative error $2^{-250}$.

**The weak-cap template.** The template was made in two steps from the plan of the weak-cap template of the 132- and 118-vertex solids ([`vertex118/weak_cap/cap.json`](../vertex118/weak_cap/cap.json)); `design.py` repeats both steps with rationals and checks that the result is exactly the stored template.

1. *Plan.* In the plan (the first two coordinates, in the frame with $y_2$ at the origin and $y_1$ at $(1, 0)$), all vertices except $y_1$ were turned about $y_2$ by about $16.8^\circ$; then $y_3$ and three interior vertices (`part7_gPj`, `part7_gPk`, `part7_gPm`) were turned back by the same angle about the interior vertex `part7_y`. The two turns are rational rotations: their half-angle tangent is the rational number that is $\tan 8.4^\circ$ in double precision. The angle of the rim at $y_2$, about $138.9^\circ$ in the published template, is about $155.2^\circ$ after the two turns.
2. *Heights.* The triangulation of the template is *stacked*: starting from the rim triangle, the eight interior vertices can be added one at a time, each strictly inside a triangle of the triangulation built so far. The first of them is given the height 1 (before the height factor). Each later vertex is put above its triangle at exactly half of the largest height that keeps the surface convex across the three edges of that triangle. The heights of the published template are not used.

In the placed cap 2, seen from $B$, the direction of the vertex `part7_y` makes an angle of $154.8814^\circ$ with $BA$, and the guard $A B r_0$ has the angle $116.2488^\circ$ at $B$; the sum is $271.1302^\circ$. In our experiments with weak caps of this family, a cover of the spanning trees by overlapping paths, as in section 5.2, was found when this sum was larger than $270^\circ$ and was not found when it was smaller (for a few templates, with the guard angle varied in steps of about $0.01^\circ$). We state this only as the observation that guided the choice of the angles; nothing in the argument depends on it.

**The clauses of the strong caps.** With the corner $x$ at this point $A$, the 349 path clauses of the earlier solids still pass on cap 0, but one of their 200 leaf clauses does not. A new list of clauses was therefore computed for these coordinates by the first-order tool `fo_zdd` of this repository ([`small.md`](small.md), section 1): 247 path clauses and 338 leaf clauses. The first-order model is used only to find the clauses. Section 5.1 checks them on the actual coordinates, and counts their cover exactly.

## 4. Why every edge unfolding overlaps

The argument has two parts, as for the 101-vertex solid. Two local lemmas, one for each kind of cap, say that a cap that unfolds in one piece produces an overlap; for a weak cap, its designated edge must also be glued. A counting argument over the six seams then shows that in every edge unfolding some cap satisfies the hypothesis of its local lemma.

### 4.1 Gluing tree and connected caps

Fix an edge unfolding of the solid. Its glued edges form a connected graph on the 196 faces, the *dual graph* of the glued edges, in which two faces are joined when they share a glued edge.

> **Definition (gluing tree).** A *gluing tree* $T^*$ of the edge unfolding is a spanning tree of the dual graph of its glued edges (a dual spanning tree).

$T^*$ has 195 edges. The edges of $T^*$ alone fix the placement of every face up to a motion of the plane, so an overlap found along $T^*$ is an overlap of the unfolding. From here on, an edge is called *glued* if it is in $T^*$ and *cut* otherwise.

> **Definition (connected cap).** A cap is *connected* with respect to $T^*$ if its faces are connected using only interior edges of the cap that belong to $T^*$.

### 4.2 The two local lemmas

> **Local lemma 1 (strong caps).** If cap 0 or cap 1 is connected, then two of its faces overlap.

> **Local lemma 2 (weak caps).** If a weak cap is connected and its designated edge is in $T^*$, then two faces of the cap overlap, or a face of the cap overlaps its guard ($A B r_0$ for cap 2, $C D r_1$ for cap 3).

Both lemmas are checked by computer on a single cap (section 5); section 4.5 explains why such a check gives an overlap of the whole unfolding.

### 4.3 Counting

> **Counting lemma.** Let $k$ be the number of seams not in $T^*$. Then at least $k + 1$ caps are connected.

*Proof.* Remove the $6 - k$ seams in $T^*$ from $T^*$. What remains is a forest with $195 - (6 - k) = 189 + k$ edges on 196 faces, so it has $196 - (189 + k) = 7 - k$ components. No remaining edge joins two different caps, so each component lies in one cap. Each cap gives at least one component, and a cap that is not connected gives at least two. If $c$ caps are not connected, then $4 + c \le 7 - k$, so $c \le 3 - k$, and at least $4 - (3 - k) = k + 1$ caps are connected. ∎

Since $c \ge 0$, this also shows $k \le 3$.

### 4.4 Case analysis

If a strong cap is connected, local lemma 1 gives an overlap.

Otherwise, by the counting lemma, at least $k + 1$ weak caps are connected. Their designated edges are distinct seams ($AB \ne CD$), and only $k$ seams are not in $T^*$; so at most $k$ connected weak caps have their designated edge cut, and the designated edge of at least one connected weak cap is in $T^*$. Local lemma 2 gives an overlap.

### 4.5 From local to global

The local lemmas are checked on a cap in isolation; for local lemma 2, the guard is attached to the cap along the designated edge. The restriction of the global placement to a connected cap is congruent to the local development along the same tree edges, since each glued edge has its two faces on opposite sides and the faces are non-degenerate triangles.

For local lemma 2: when the designated edge is in $T^*$, the guard, which is a face of the solid, is placed across it from the cap, which is where it lies in the local development.

So an intersection of open interiors found locally is present in the unfolding.

## 5. Checking the local lemmas

All faces of the solid are triangles, so, unlike for the earlier solids, no face has to be divided for the computation.

### 5.1 Local lemma 1: rim-rooted forests and the cover

The check of local lemma 1 turns the connectivity of a strong cap into a combinatorial object on the strong-cap template, the rim-rooted forest, and covers all such forests by finitely many conditions, each of which forces an overlap. The forests are those of the 132-, 118- and 101-vertex solids, since the template has the same vertices, edges and faces; the clauses are new, and the cover is counted in another way.

> **Definition (rim-rooted forest).** A *rim-rooted forest* of the strong-cap template is a set of interior edges of the template which, together with all vertices of the template, forms a forest with exactly three components, each containing exactly one of the three rim vertices $x, u, y$.

> **Rim-rooted forest lemma.** Let $C$ be a strong cap that is connected with respect to $T^*$. Then the cut interior edges of $C$, together with the vertices of $C$, form a forest with exactly three components, each containing exactly one of the three rim vertices of $C$.

*Proof.* Since $T^*$ is a tree and $C$ is connected, the glued interior edges of $C$ form a spanning tree of the dual graph of $C$. Regard $C$ as a plane graph with one outer face. Adding to this tree the dual edge of one rim edge, which joins the outer face, gives a spanning tree of the dual graph of the plane graph. By planar duality, the edges not crossed by this dual spanning tree, namely the cut interior edges and the other two rim edges, form a spanning tree of the vertex graph of $C$. The two remaining rim edges form a path through the three rim vertices; removing them from this spanning tree leaves a forest with three components, each containing exactly one rim vertex. ∎

So the cut interior edges of a connected strong cap form a rim-rooted forest of the template.

**Count (exact).** The strong-cap template has 2,247,851,612,225,363,333,449,728 rim-rooted forests: the determinant of the Laplacian of its vertex graph with the three rim rows and columns removed. This number is computed again here.

**Clauses (exact).** A *clause* is a condition on a rim-rooted forest, of one of two kinds:

- a *path clause* is a dual path in the template, that is, a sequence of faces in which consecutive faces share an interior edge; a forest satisfies it if none of the edges crossed by the path is in the forest;
- a *leaf clause* is a condition on the cut edges around an interior vertex, of the same form as the leaf clauses of the other solids ([`proof.md`](proof.md)); we also call it a *fan*.

The list has 585 clauses: 247 path clauses ([`strong_cap/paths.jsonl`](../vertex100/strong_cap/paths.jsonl)) and 338 leaf clauses ([`strong_cap/leaves.jsonl`](../vertex100/strong_cap/leaves.jsonl)). The same list serves both strong caps.

**Cover (exact).** Every rim-rooted forest satisfies at least one of the 585 clauses. This is counted with a zero-suppressed decision diagram (ZDD), by the tool `cpp/survivor_loop` of this repository (built on TdZdd), in the same way as for the first two solids of the repository ([`proof.md`](proof.md); `python/durer/cover.py`):

- the ZDD of the spanning trees of the vertex graph of the template that contain the rim edges $xu$ and $xy$ is built. Removing these two edges from such a tree gives a rim-rooted forest, and every rim-rooted forest arises exactly once. The count of this ZDD is checked to equal the determinant above;
- for each path clause, the forests that satisfy it are removed; the 247 paths cross 247 different sets of edges;
- for each leaf clause, the forests that satisfy it are removed, by the filter that `python/durer/cover.py` uses for the leaves of the other solids;
- the count of what is left is 0.

**Coordinates used for the checks.** In caps 0 and 1, the overlap checks use the actual rational coordinates of the cap in the solid: the shape is the template with heights scaled and $x$ replaced by $A$, turned by $\rho$ in cap 1. Before the checks, the faces of each cap in the solid are compared with the faces of the template, vertex by vertex.

**Overlap for each clause.** On each of the two strong caps, every clause of the list is checked to force an overlap.

- *Path clauses.* The faces of the path are laid out rigidly along the glued edges of the path, and two faces of the path have intersecting open interiors. This is checked with outward-rounded 3072-bit intervals by the *separating axis test*: two triangles have intersecting open interiors when, in both directions, for each directed edge of one triangle some vertex of the other lies strictly on its inner side.
- *Leaf clauses.* The relative displacement of two faces is bounded by a leading term plus an explicit error bound, and the inequality that forces their open interiors to intersect is checked for all forests satisfying the clause, by the same certificate checker as for the other solids (`python/durer/certify.py`). The argument behind this is lemmas 2 to 6 and theorem A of [`proof.md`](proof.md) (lemma 7 there concerns seed paths and is not used). The data are as follows.
  - *Plan.* The coordinates are taken in an orthonormal frame with origin at the image of $x$ ($A$ in cap 0, $C$ in cap 1), first axis towards the image of $u$ ($B$, resp. $D$) and third axis normal to the plane of the rim, with all coordinates divided by the distance from the origin to the image of $u$. They are computed at 6144 bits. It is checked that every face is counterclockwise with positive area in the plan, that every interior vertex projects strictly inside the rim triangle, and that the polygon of gradients around each interior vertex is strictly convex, the hypothesis of lemma 2 of [`proof.md`](proof.md).
  - *Scale.* The heights of the plan are written as $2^{-512} H$ with $H = 2^{512} \times$ (normalized height), and the certificate is checked for every $s$ with $0 < s \le s_0 = 2^{-512}$, where the heights are $s H$; the actual cap is the case $s = s_0$. It is checked that $\varepsilon_0 \le 1/2$, as lemmas 3 and 5 require. The bound $\Phi = 544\varepsilon$ of lemma 3 is still valid, since a cap has 81 faces and so at most 80 steps, and $4 \cdot 80 \le 544$.
  - *Enclosures.* The quantities that the checker takes from the cap are replaced by one-sided rational enclosures computed from the 6144-bit coordinates: the angle-deficit coefficients $c_u$ of lemma 2 by upper bounds (the checker uses them only in upper error bounds), the coefficients used in the signed leading term by intervals, twice the face areas by lower bounds, and the largest squared gradient norm by an upper bound.
  - The inequalities are checked with outward-rounded 4096-bit intervals.
- *Result.* In each of the two strong caps, 247 of 247 path clauses and 338 of 338 leaf clauses pass.

Together: if a strong cap is connected, its cut interior edges form a rim-rooted forest, this forest satisfies some clause of the list, and that clause forces two faces of the cap to overlap.

### 5.2 Local lemma 2: spanning trees of a weak cap

Local lemma 2 is checked on each of the two weak caps with its actual coordinates in the solid, with its guard attached along the designated edge. The *local dual graph* of a weak cap has as nodes the faces of the cap and the guard, two of them joined when they share an edge. The guard shares only the designated edge with the cap (checked), so it is a leaf of this graph.

If the cap is connected and its designated edge is in $T^*$, then the glued interior edges of the cap form a spanning tree of the dual graph of the cap (they are acyclic, since $T^*$ is a tree), and adding the designated edge gives a spanning tree of the local dual graph. The numbers of these spanning trees are:

| Cap | Nodes of the local dual graph | Edges | Spanning trees | Paths used |
|---|---|---|---|---|
| 2 | 18 (17 faces and the guard) | 25 | 46,823 | 143 |
| 3 | 18 (17 faces and the guard) | 25 | 46,823 | 143 |

Each count is computed by the matrix-tree theorem and agrees with the count of a decision diagram of all spanning trees, which is used for the cover below.

**Paths.** The paths are stored in [`weak-certificate.json`](../vertex100/weak-certificate.json), 143 for each cap; cap 3 is the image of cap 2 under $\rho$, and its paths are the same sequences in the numbering of its own faces. A path is a sequence of distinct triangles of the cap together with the guard, in which consecutive triangles share an edge. For each path it is checked that, when the triangles of the path are developed along the shared edges, the two end triangles have intersecting open interiors. This is checked with outward-rounded 4096-bit intervals by the separating axis test of section 5.1.

**Cover.** Each path requires a set of edges, the edges it crosses. For each verified path, the spanning trees that contain all edges of its set are removed from the decision diagram; after all paths of the cap, no spanning tree is left. So every spanning tree of the local dual graph contains all edges crossed by some verified path. A spanning tree that contains these edges places the faces of that path as in the development of the path, so its two end faces overlap. Hence every spanning tree, and so every gluing tree in the situation of local lemma 2, gives an overlap.

### 5.3 A second check of the weak caps

The check of section 5.2 uses the code of the earlier solids ([`weak.py`](../vertex100/weak.py) and `weak_cap/`). [`recheck_weak.py`](../vertex100/recheck_weak.py) repeats it with code of its own, which shares no code with them: it uses the ball arithmetic of `python-flint`, where `weak_cap/` has its own interval arithmetic.

- the local dual graph is rebuilt from the faces of the solid, and its spanning trees are listed one by one: each of the $\binom{25}{17} = 1{,}081{,}575$ sets of 17 edges is tested for being a tree. This gives 46,823 trees, the number of the matrix-tree theorem;
- each of the 143 paths is developed in ball arithmetic at 4096 bits, each triangle being put on the far side of the edge it shares with the previous one; then a rational point is computed and shown, by six strict sign checks in ball arithmetic, to lie strictly inside both the first and the last triangle of the path;
- each of the 46,823 trees is checked to contain all edges crossed by at least one of these paths.

Both caps pass. This second check covers the weak caps only; for the strong caps there is no second implementation here.

## 6. Running the check

Needed: Python 3.11 or newer with `python-flint`, and the tools of this repository built by `make build` (a C++17 compiler, MPFR, GMP, CMake; see the [README](../README.md)). `drat-trim` is not needed. From the repository root:

```sh
make build
```

```sh
make vertex100
```

The second command runs `vertex100/verify.py` and takes about 20 seconds on our machine. The Python interpreter is set by the variable `PY100`; with `uv`:

```sh
make vertex100 PY100="uv run --python 3.12 --with python-flint python"
```

The checks are assertions, so Python must not be run with `-O`; `verify.py` refuses to run in that case. Any failed check stops the script with an error.

[`construct.py`](../vertex100/construct.py) rebuilds the solid from [`recipe.json`](../vertex100/recipe.json) and the strong-cap template [`strong_cap/cap.json`](../vertex100/strong_cap/cap.json), and checks that the result, written as JSON, equals the decompressed [`solid.json.gz`](../vertex100/solid.json.gz) byte for byte. It prints one line saying that the coordinates, the oriented faces, the faces and vertices of each cap and the vertex names agree for the 100 vertices; given a file name, it also writes the rebuilt solid there.

[`verify.py`](../vertex100/verify.py) first rebuilds the solid with `construct.py` and checks that it equals the decompressed `solid.json.gz` byte for byte; then it reads the solid and prints, in order:

1. one line saying that the solid is rebuilt exactly, with the SHA-256 of the decompressed `solid.json.gz`;
2. one line with the counts of section 3.5: 100 extreme vertices, 294 edges, 196 triangular faces, 19,012 strict sign checks, four caps, six seams, and distinct guards on $AB$ and $CD$;
3. one line with the number of rim-rooted forests and the result of the cover (section 5.1): 247 path edge sets and 338 leaf clauses leave 0 forests;
4. one line of JSON for each strong cap, cap 0 first, with the cap number, its rim, the SHA-256 of the decompressed `solid.json.gz`, the numbers of path and leaf clauses, the lists of failed path and leaf clauses (both empty), and the precisions of section 5.1, followed by one line saying that the path and leaf clauses of both strong caps are verified;
5. one line of JSON for each weak cap, with the cap number, its designated edge, the face of the cap and the guard on that edge, the strong cap that contains the guard, the third vertex of the guard, the numbers of paths and spanning trees of section 5.2, the number of spanning trees left uncovered (0), the interval precision, and, as information only, the base-2 logarithm (rounded down) of the smallest overlap margin among the paths;
6. one line for each weak cap with the result of the second check of section 5.3;
7. a last line saying that all local conditions of the counting argument are verified.

Reading the output:

- A `cell` is a cap placed in the solid, numbered as in section 3.1.
- `ridges` are edges, `facets` are faces, `disks` are caps; `fans` are leaf clauses; `seam` in a weak-cap line is the designated edge.
- Vertex numbers: 0 is $A$, 1 is $B$, 2 is $C$, 3 is $D$, 4 is $r_0$, 44 is $r_1$. So the designated edge `[0, 1]` is $AB$ and `[2, 3]` is $CD$, and the third vertex of the guard is 4 for cap 2 and 44 for cap 3.
- `path_bits` is the interval precision of the path clauses, `chart_bits` the precision of the coordinates used for the leaf clauses, `fan_bits` the interval precision of the leaf-clause inequalities, and `fan_scale_exponent` the exponent $-512$ of the heights (section 5.1).

`make vertex100-design` runs [`design.py`](../vertex100/design.py), which checks the three facts of section 3.6 (the weak-cap template is rebuilt exactly from the published one; the triangle $ABD$ is similar to its rim; the height vector is orthogonal to the plane $ABD$) and prints the angles and lengths quoted there. It needs only the Python standard library and is not part of the argument.

There is no viewer page for this solid.

## 7. Files

All paths are in [`vertex100/`](../vertex100/).

| Path | Contents |
|---|---|
| `recipe.json` | The point $A$, the number $\eta$ of the half-turn axis, the weak-cap template and the height vector of cap 2 (section 3.5) |
| `construct.py` | Rebuilding the solid and comparing it with `solid.json.gz` (section 6) |
| `verify.py` | The rebuild, convexity, caps, seams, designated edges and guards (section 3.5); runs the checks of both local lemmas (section 5) |
| `strong.py`, `chart.py` | The check of the path and leaf clauses of a strong cap on the actual coordinates, and the count of the cover of the rim-rooted forests with the ZDD tool (section 5.1) |
| `strong_cap/` | The strong-cap template (`cap.json`, `topology.json`) and the script that develops paths (`hinges.py`), the same files as in `vertex101/strong_cap/`; the path and leaf clauses of this solid (`paths.jsonl`, `leaves.jsonl`) |
| `weak.py`, `weak_cap/` | The check of section 5.2: the spanning trees of the local dual graph of a weak cap with its guard, and the overlaps of the certificate paths. `weak.py` uses only the function `fan_triangulation` of `weak_cap/verify_polygons.py`, the functions `incidence` and `tree_count` and the class `Develop` of `weak_cap/develop.py`, and `EdgeFamilies` and `edge_order` of `weak_cap/tree_cover.py`; their command-line entry points are not used |
| `recheck_weak.py` | The second check of the weak caps (section 5.3) |
| `solid.json.gz` | All 100 rational coordinates and the 196 faces, in the coordinates of the solid, with the faces and vertices of each cap |
| `weak-certificate.json` | The paths of section 5.2 for caps 2 and 3, with the designated edge and the guard of each cap |
| `design.py` | The checks and numbers of section 3.6; it reads the weak-cap template of `vertex118/weak_cap/cap.json` (not part of the argument) |

## 8. What is not done

- The local lemmas and their application to this solid have not yet been checked by a person: that a forest satisfying a path clause places the faces of the path as in its development, the overlap lemma for leaves of [`proof.md`](proof.md) with its error estimate for the fans, the rim-rooted forest lemma, the reduction of local lemma 2 to the spanning trees of the local dual graph and the use of the guards (sections 4.5 and 5.2), and the argument of section 4 (the gluing tree, the counting, the case analysis, the step from local to global). These are the lemmas of [`vertex101.md`](vertex101.md).
- The code in `vertex100/` has not been read by a person.
- The ZDD tool (`cpp/survivor_loop`, with TdZdd) is trusted for the cover of the rim-rooted forests, and its clause filter (`cpp/survivor_loop/src/branch_filter.hpp`) has not been read by a person. Unlike for the 101-vertex solid, there is no proof of the cover that an independent program checks.
- In the leaf clauses, the replacement of the exact quantities of [`proof.md`](proof.md) by the one-sided enclosures of section 5.1 (in `chart.py`) has not been checked by a person.
- The clauses of the strong caps were found with the first-order model of [`small.md`](small.md). The model is not part of the argument, and nothing about it is claimed here.
- The scripts that solved the frame and that searched for the clauses and the paths are not in this repository (see [PROVENANCE.md](../PROVENANCE.md)); `design.py` checks only the facts listed in section 3.6. Nothing in the argument depends on how these data were found.
- Only the height factor $2^{-528}$ is checked.
- When this page was written we did not know whether a convex polyhedron with fewer than 100 vertices and no net exists. Added on 2026-12-08: E. D. Demaine published a solid with 87 vertices (<https://github.com/edemaine/ununfoldable-convex>; not checked by us), and [`vertex70.md`](vertex70.md) gives a proof draft for a solid with 70 vertices built from his caps.
