# A convex polyhedron with 70 vertices and no net

This page describes a convex polyhedron with 70 vertices and rational coordinates for which, by the proof draft below, every edge unfolding overlaps; its files are in [`vertex70/`](../vertex70/). **Its two cap templates are due to Erik D. Demaine**, who published them, together with an 87-vertex solid built from them, in <https://github.com/edemaine/ununfoldable-convex> (we read commit `a5c5464dcdaa908c6030629a8cee6452c900f7f4` on 2026-12-08). What is done here is to place these two templates on a tetrahedron in the way of the 100-vertex solid of [`vertex100.md`](vertex100.md): two strong caps and two weak caps, which gives $4 + 2 \cdot 25 + 2 \cdot 8 = 70$ vertices, and to check the result with the programs of this repository. The argument is the one of [`vertex100.md`](vertex100.md), sections 4 and 5; this page gives the solid, says how the argument is read for it, and lists what the computer checks.

> [!IMPORTANT]
> **Status: proof draft; the finite computation is complete.** All computer checks pass. The local lemmas, the overlap lemmas they use, and their application to this solid have not yet been checked by a person (section 7). The claim is made for one solid only. We did not run or check the programs and proofs of Demaine's repository; from it we took coordinate tables only (section 6).

## 1. The claim

Edge unfoldings and overlaps are defined as in [`vertex100.md`](vertex100.md), section 1.

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates and 70 vertices such that every edge unfolding of it overlaps.

The claim is made for one solid, built in section 2. Its construction contains a *height factor* (section 2.4), which scales the heights of both cap templates and is fixed at $2^{-528}$; nothing is claimed for other values of the height factor.

Data of the solid:

- 70 vertices, all of them extreme points;
- 204 edges;
- 136 faces, all triangles;
- Euler's formula: $70 - 204 + 136 = 2$;
- all coordinates rational;
- the solid is mapped to itself by a half-turn (section 2.4);
- 12 vertices have degree 3 (six in each strong cap).

Comparison. The column for the 87-vertex solid repeats what Demaine's repository states (`docs/PROGRESSION.md` there); we have not checked it.

| | 100-vertex solid ([`vertex100.md`](vertex100.md)) | Demaine's 87-vertex solid | 70-vertex solid |
|---|---|---|---|
| Vertices, edges, faces | 100, 294, 196 | 87, 255, 170 | 70, 204, 136 |
| Frame | tetrahedron | four vertices; one cap on one side, three pieces around a frame vertex on the other | tetrahedron |
| Larger caps | two, with 40 interior vertices | three, with 25 interior vertices | two, with 25 interior vertices |
| Smaller caps | two, with 8 interior vertices | one, with 8 interior vertices | two, with 8 interior vertices |
| Least degree of a vertex | 3 | 4 | 3 |
| Height | height factor $2^{-528}$ | total height about $2.5 \times 10^{-10}$ of the diameter | height factor $2^{-528}$ |
| Checked by | the programs of this repository | Demaine's programs (not run by us) | the programs of this repository |

So the 70-vertex solid has fewer vertices, but it is far flatter than the 87-vertex solid and, unlike it, has vertices of degree 3.

## 2. Construction

### 2.1 Frame and caps

Frame, caps, rims, interior vertices, seams and templates are defined as in [`vertex100.md`](vertex100.md), section 3.1. The frame consists of four points $c, r_1, r_2, d$, the vertices of a tetrahedron, and the surface of the solid is divided into four caps, one on each face of the tetrahedron. The six seams are the six edges of the tetrahedron.

| Cap | Kind | Rim | Interior vertices | Faces | Designated edge | Guard |
|---|---|---|---|---|---|---|
| 0 | strong | $c\, r_1\, r_2$ | 25 | 51 triangles | | |
| 1 | strong | $d\, r_2\, r_1$ | 25 | 51 triangles | | |
| 2 | weak | $c\, r_1\, d$ | 8 | 17 triangles | $c\, r_1$ | $c\, r_1\, h_0$ |
| 3 | weak | $d\, r_2\, c$ | 8 | 17 triangles | $d\, r_2$ | $d\, r_2\, h_1$ |

Vertex count: $4 + 2 \cdot 25 + 2 \cdot 8 = 70$. Edge count: the caps have $75, 75, 24, 24$ interior edges, and with the six seams this gives $198 + 6 = 204$ edges. The two strong caps share the short edge $r_1 r_2$; the two weak caps share the long edge $c\, d$.

### 2.2 Strong caps

**Strong-cap template.** The template is Demaine's cap `cap_28v_3rim_stacked` (file `examples/champions/cap_28v_3rim_stacked.json` of his repository; our copy of its tables is [`incoming/demaine-a5c5464/cap_28v_3rim_stacked.tables.json`](../incoming/demaine-a5c5464/cap_28v_3rim_stacked.tables.json)): a disk with 28 vertices (the rim vertices, named $A, C, B$ there, and 25 interior vertices), 51 triangles and 78 edges, of which 75 are interior. Its rim lies in the plane of height 0, with $C = (10, 4)$ and $B = (-10, 5)$. The rim vertex $A$ lies on exactly two triangles of the template, $A\,C\,r$ and $B\,A\,r$, where $r$ is an interior vertex.

One change is made: **the corner $A$ is moved to 20 times its position**, from $(10, -8)$ to $(200, -160)$. All other vertices and all heights are kept, so only the two triangles at $A$ change. The result is stored in [`strong_cap/cap.json`](../vertex70/strong_cap/cap.json). Cap 0 is this cap with the heights multiplied by the height factor; cap 1 is its image under the half-turn $\rho$ of section 2.4. The rim $(A, C, B)$ is sent to

- $(c, r_1, r_2)$ for cap 0;
- $(d, r_2, r_1)$ for cap 1.

The image of $r$ in strong cap $i$ is written $h_i$. The image of the triangle $A\,C\,r$ is the face $c\, r_1\, h_0$ of cap 0 and the face $d\, r_2\, h_1$ of cap 1; these two faces are the guards of section 2.3. The angles of the rim triangle $c\, r_1\, r_2$ are about $142.0630^\circ$ at $r_1$, $35.2948^\circ$ at $r_2$ and $2.6422^\circ$ at $c$ (double precision).

### 2.3 Weak caps, designated edges and guards

**Weak-cap template.** A disk with 11 vertices (three rim vertices $Y, r, s$ and 8 interior vertices $t_4, \dots, t_{11}$), 17 triangles and 27 edges, of which 24 are interior. It is stored in [`recipe.json`](../vertex70/recipe.json) (`weak_points`, `weak_faces`, `weak_names`). It is made from the small piece, called the blocker there, of the bottom cap of Demaine's 87-vertex solid (file `examples/champions/polyhedron_87v_170f_zerodeg3_r12_finite_z_certified.json`; our copy of the rows used is [`incoming/demaine-a5c5464/polyhedron_87v_bot_cap.rows.json`](../incoming/demaine-a5c5464/polyhedron_87v_bot_cap.rows.json)): the vertices 4 to 11 of that cap together with its vertices 2, 3 and 0 (named $C$, $r$, $A$ there), which are $Y$, $r$, $s$ here.

- *Plan.* The first two coordinates are kept, with $r = (0, 0)$ and $s = (10, 0)$, except for the far corner $Y$ (below).
- *Heights.* The height of a vertex is its height in the 87-vertex solid minus the height, at the same place, of the plane through $C$, $A$, $r$ there. So the rim of the template has height 0 and the interior vertices have positive heights.
- *The far corner.* $Y$ is moved, in the plane of height 0, to the place where the triangle $Y\, r\, s$ is similar to the face $c\, r_1\, d$ of the tetrahedron (up to the rounding of a square root to a rational). The angle of the rim at $r$, about $179.43^\circ$ in the 87-vertex solid, becomes $170.0000^\circ$.

The rim $(Y, r, s)$ is sent to

- $(c, r_1, d)$ for cap 2;
- $(d, r_2, c)$ for cap 3, which is the image of cap 2 under $\rho$.

**Designated edges.** The *designated edge* of a weak cap is the image of the rim edge $Y r$ of its template: $c\, r_1$ for cap 2 and $d\, r_2$ for cap 3. These are two distinct seams, opposite edges of the tetrahedron.

**Guards.** The *guard* of a weak cap is the face of the solid on the other side of its designated edge: the triangle $c\, r_1\, h_0$ of cap 0 for cap 2, and the triangle $d\, r_2\, h_1$ of cap 1 for cap 3. Each guard is a triangle of a strong cap, and its third vertex is not a vertex of the weak cap.

### 2.4 Placement and convexity

The frame points $c = (200, -160, 0)$, $r_1 = (10, 4, 0)$ and $r_2 = (-10, 5, 0)$ are the rim of the strong cap of section 2.2. Let $e = r_2 - r_1$, and let $\rho$ be the half-turn about the line through the midpoint of $r_1 r_2$ with direction $(-k e_2, k e_1, 1)$, where $k = -2721/382510$. This direction is orthogonal to $r_1 r_2$, so $\rho$ exchanges $r_1$ and $r_2$. The point $d$ is $\rho(c)$.

1. The heights of both templates are multiplied by the height factor $2^{-528}$.
2. Cap 0 is placed by the identity map. Cap 2 is placed by the rational affine map that sends the three rim vertices of the weak-cap template to $c, r_1, d$ and the direction of the height to a fixed rational vector, the *height vector* of the cap (`weak_column` in `recipe.json`).
3. Caps 1 and 3 are the images of caps 0 and 2 under $\rho$.

Since $\rho$ exchanges $r_1$ with $r_2$ and $c$ with $d$, it maps the solid to itself. The numbers $k$ (`axis_k`), the weak-cap template and the height vector are recorded in [`recipe.json`](../vertex70/recipe.json); together with `strong_cap/cap.json` they determine every vertex of the solid.

Convexity is checked exactly with rationals, as for the 100-vertex solid ([`vertex100.md`](vertex100.md), section 3.5): every face is a non-degenerate triangle, and every vertex not on a face lies strictly on the inner side of its plane ($9{,}112 = 70 \cdot 136 - 3 \cdot 136$ strict sign checks); each vertex is an extreme point; each edge lies on exactly two faces and Euler's formula holds; each of the four caps is a disk whose boundary is its rim; the edges between different caps are exactly the six seams; the designated edges $c\, r_1$ and $d\, r_2$ are distinct seams, and the face across each of them is the guard of section 2.3.

### 2.5 Relation to the 100-vertex solid

Rename the frame of the 100-vertex solid by $A \mapsto r_1$, $B \mapsto c$, $C \mapsto r_2$, $D \mapsto d$. Then the two solids have the same arrangement: strong caps on $ABC$ and $CDA$, weak caps on $ABD$ and $CDB$ with designated edges $AB$ and $CD$, and each guard the face of a strong cap across the designated edge. What differs are the templates (25 interior vertices instead of 40 in a strong cap; another template with 8 in a weak cap) and the shape of the tetrahedron.

### 2.6 Remark on the design

The argument uses only the resulting rational coordinates. This section says how they were chosen; it is not part of the argument. The numbers are in double precision; [`design.py`](../vertex70/design.py) rebuilds `strong_cap/cap.json` and `recipe.json` exactly from the copied tables and prints the angles.

**The frame.** The edges of the tetrahedron have lengths $|c\, r_1| = |r_2 d| \approx 250.99$, $|c\, r_2| = |r_1 d| \approx 267.07$, $|c\, d| \approx 516.09$ and $|r_1 r_2| \approx 20.025$. Its dihedral angles are about $16.21^\circ$ at $r_1 r_2$, $149.53^\circ$ at $c\, d$, $111.71^\circ$ at $c\, r_1$ and $r_2 d$, and $98.66^\circ$ at $c\, r_2$ and $r_1 d$. At $r_1$ the face angles are $142.0630^\circ$ (strong cap 0), $170.0000^\circ$ (weak cap 2) and $35.2948^\circ$ (strong cap 1), with sum $347.36^\circ$; at $c$ and $d$ the sum is $12.64^\circ$. The number $k$ was found by bisection so that the angle of $c\, r_1\, d$ at $r_1$ is $170^\circ$, and then rounded to a rational with a small denominator.

**The guard angle.** In the placed cap 2, seen from $r_1$, the direction of the nearest interior vertex $t_4$ makes an angle of $161.3817^\circ$ with $r_1 c$, and the guard $c\, r_1\, h_0$ has the angle $117.3992^\circ$ at $r_1$; the sum is $278.78^\circ$. As for the weak caps of the 100-vertex solid ([`vertex100.md`](vertex100.md), section 3.6), in our experiments a cover of the spanning trees by overlapping paths was found when this sum was larger than $270^\circ$ and not when it was smaller: for the blocker as it is in the 87-vertex solid (the first angle is then $170.81^\circ$), with an artificial guard, the cover appeared between the guard angles $99.185^\circ$ and $99.192^\circ$. We state this only as the observation that guided the design.

**Why the corner of the strong cap is moved.** Moving $A$ outwards makes the guard angle at $C$ larger: it is about $68.2^\circ$ in the published cap and $117.4^\circ$ with the factor 20. In the first-order model of [`small.md`](small.md), the cap keeps the property that no rim-rooted forest unfolds without overlap for the factors 1, 2, 5, 20, 100 and 1000 that we tried.

**The cap without vertices of degree 3.** Demaine's repository also has a 28-vertex cap whose vertices all have degree at least 4 (`cap_28v_3rim_zerodeg3`; a copy of its tables is in `incoming/demaine-a5c5464/`). We could not use it in this frame: convexity limits its guard angle to at most about $95.54^\circ$, less than the $99.19^\circ$ that the blocker needs, and the other changes of its corner that we tried left rim-rooted forests without overlap in the first-order model. This is why the 70-vertex solid has vertices of degree 3.

**The clauses and the paths.** The clauses of the strong caps (125 path clauses and 319 leaf clauses) were computed for these coordinates by the first-order tool `fo_zdd` of this repository ([`small.md`](small.md), section 1), and the paths of the weak caps by a search over overlapping paths. Section 3 checks them on the actual coordinates. The certificates of Demaine's repository are not used.

The scripts of these experiments and searches are not in this repository ([PROVENANCE.md](../PROVENANCE.md)).

## 3. Why every edge unfolding overlaps

The argument is that of [`vertex100.md`](vertex100.md), sections 4 and 5, with the renaming of section 2.5. Section 4 there (the gluing tree, connected caps, the two local lemmas, the counting lemma, the case analysis and the step from local to global) uses only this: the surface is divided into four caps on the faces of a tetrahedron, with 136 faces in place of 196 in the count; two of the caps are strong and two are weak; the designated edges of the two weak caps are distinct seams; and the guard of a weak cap is a face of the solid across its designated edge. All of this is checked for the 70-vertex solid (section 2.4). The two local lemmas read:

> **Local lemma 1 (strong caps).** If cap 0 or cap 1 is connected, then two of its faces overlap.

> **Local lemma 2 (weak caps).** If a weak cap is connected and its designated edge is in the gluing tree, then two faces of the cap overlap, or a face of the cap overlaps its guard ($c\, r_1\, h_0$ for cap 2, $d\, r_2\, h_1$ for cap 3).

They are checked as in [`vertex100.md`](vertex100.md), section 5, with the following data.

### 3.1 Local lemma 1

- **Rim-rooted forests.** A rim-rooted forest of the strong-cap template is a set of interior edges which, with all 28 vertices, forms a forest with three components, each containing one of the rim vertices $A, C, B$. There are 1,685,848,191,816,256 of them (the determinant of the Laplacian of the vertex graph with the three rim rows and columns removed). Moving the corner $A$ does not change the graph of the template.
- **Clauses.** 125 path clauses ([`strong_cap/paths.jsonl`](../vertex70/strong_cap/paths.jsonl)) and 319 leaf clauses ([`strong_cap/leaves.jsonl`](../vertex70/strong_cap/leaves.jsonl)); the same list serves both strong caps.
- **Cover (exact).** Every rim-rooted forest satisfies at least one of the 444 clauses: the ZDD of the spanning trees of the vertex graph that contain the rim edges $AC$ and $AB$ has 1,685,848,191,816,256 members, and after removing the forests that satisfy a clause nothing is left (the tool `cpp/survivor_loop`, as for the 100-vertex solid). The 125 paths cross 125 different sets of edges.
- **Overlap for each clause.** On the actual rational coordinates of caps 0 and 1: the path clauses with outward-rounded 3072-bit intervals; the leaf clauses with the checker `python/durer/certify.py`, coordinates at 6144 bits, inequalities at 4096 bits, heights written as $2^{-512} H$. The plan of a strong cap has its origin at the image of $A$ ($c$ in cap 0, $d$ in cap 1) and its first axis towards the image of $C$ ($r_1$, resp. $r_2$), with all coordinates divided by $|c\, r_1|$. The bound $\Phi = 544\varepsilon$ of lemma 3 of [`proof.md`](proof.md) is valid, since a cap has 51 faces and so at most 50 steps. In each of the two strong caps, 125 of 125 path clauses and 319 of 319 leaf clauses pass.

### 3.2 Local lemma 2

Each weak cap is checked with its actual coordinates in the solid and its guard attached along the designated edge.

| Cap | Nodes of the local dual graph | Edges | Spanning trees | Paths used |
|---|---|---|---|---|
| 2 | 18 (17 faces and the guard) | 25 | 63,800 | 151 |
| 3 | 18 (17 faces and the guard) | 25 | 63,800 | 151 |

The paths are stored in [`weak-certificate.json`](../vertex70/weak-certificate.json). For each path the two end triangles of its development have intersecting open interiors (outward-rounded 4096-bit intervals), and after removing, for each path, the spanning trees that contain all edges it crosses, no spanning tree is left.

The second check of [`vertex100.md`](vertex100.md), section 5.3, is run as well ([`recheck_weak.py`](../vertex70/recheck_weak.py)): the 63,800 spanning trees are listed one by one among the $\binom{25}{17} = 1{,}081{,}575$ sets of 17 edges, each of the 151 paths is developed in ball arithmetic at 4096 bits with a rational point strictly inside both end triangles, and every tree contains all edges crossed by one of the paths.

## 4. Running the check

Needed: what `make vertex100` needs (Python 3.11 or newer with `python-flint`, and the tools built by `make build`; see the [README](../README.md)). From the repository root:

```sh
make build
```

```sh
make vertex70
```

The second command runs `vertex70/verify.py` and takes about 15 seconds on our machine. The Python interpreter is set by the variable `PY100`, as for `make vertex100`. The checks are assertions, so Python must not be run with `-O`.

[`construct.py`](../vertex70/construct.py) rebuilds the solid from `recipe.json` and `strong_cap/cap.json` and checks that the result, written as JSON, equals the decompressed [`solid.json.gz`](../vertex70/solid.json.gz) byte for byte. [`verify.py`](../vertex70/verify.py) first does the same and then prints the lines described in [`vertex100.md`](vertex100.md), section 6, with the numbers of this solid: 70 extreme vertices, 204 edges, 136 triangular faces, 9,112 strict sign checks; 125 path edge sets and 319 leaf clauses leave 0 of the 1,685,848,191,816,256 rim-rooted forests; in each strong cap 125 paths and 319 leaf clauses with no failure; in each weak cap 151 paths and 0 of 63,800 spanning trees left; the second check of the weak caps.

Vertex numbers in the output: 0 is $c$, 1 is $r_1$, 2 is $r_2$, 3 is $d$, 4 is $h_0$, 29 is $h_1$. So the designated edge `[0, 1]` is $c\, r_1$ and `[2, 3]` is $d\, r_2$.

`make vertex70-design` runs [`design.py`](../vertex70/design.py), which checks the SHA-256 of the copied tables, rebuilds `strong_cap/cap.json` and `recipe.json` exactly from them, and prints the angles of section 2.6. It needs only the Python standard library and is not part of the argument.

## 5. Files

All paths are in [`vertex70/`](../vertex70/).

| Path | Contents |
|---|---|
| `recipe.json` | The number $k$ of the half-turn axis, the weak-cap template and the height vector of cap 2 (section 2.4) |
| `construct.py` | Rebuilding the solid and comparing it with `solid.json.gz` |
| `verify.py` | The rebuild, convexity, caps, seams, designated edges and guards; runs the checks of both local lemmas |
| `strong.py`, `chart.py` | The check of the path and leaf clauses of a strong cap, and the count of the cover with the ZDD tool; the scripts of `vertex100/` with the numbers of this solid |
| `strong_cap/` | The strong cap (`cap.json`, `topology.json`), the script that develops paths (`hinges.py`, as in `vertex100/strong_cap/`), and the clauses (`paths.jsonl`, `leaves.jsonl`) |
| `weak.py`, `weak_cap/` | The check of local lemma 2; the scripts of `vertex100/` with the numbers of this solid |
| `recheck_weak.py` | The second check of the weak caps |
| `solid.json.gz` | All 70 rational coordinates and the 136 faces, with the faces and vertices of each cap |
| `weak-certificate.json` | The paths of section 3.2 for caps 2 and 3, with the designated edge and the guard of each cap |
| `design.py` | The checks and numbers of section 2.6; it reads `incoming/demaine-a5c5464/` (not part of the argument) |
| `faces88/` | The same solid with 88 faces ([`vertex70-faces88.md`](vertex70-faces88.md)) |

## 6. What comes from Demaine's repository

- Three coordinate tables, copied by hand from the pages of the repository at commit `a5c5464` and compared with the originals by SHA-256 ([`incoming/README.md`](../incoming/README.md)): the plan, heights and faces of the caps `cap_28v_3rim_stacked` and `cap_28v_3rim_zerodeg3`, and 13 rows of the bottom cap of the 87-vertex solid. The list of the 17 faces of the blocker was extracted by us from the face list of that solid; that these are the faces of the lower hull is checked by the convexity check of section 2.4.
- We read the README and `docs/PROGRESSION.md` of that repository. We did not run any of its programs, and we did not read its Lean files.
- That repository had no licence file when we read it. The copied tables are numbers taken from it, with attribution; they are not covered by the licence of this repository ([NOTICE](../NOTICE)).

## 7. What is not done

- Everything listed in [`vertex100.md`](vertex100.md), section 8, applies here as well: the local lemmas and their application, the overlap lemma for leaves of [`proof.md`](proof.md), the argument on the tetrahedron, the code, the trust in the ZDD tool, and the one-sided enclosures in `chart.py` have not been checked by a person.
- That the argument of the 100-vertex solid can be read for this solid as in section 3 has not been checked by a person. The weak-cap template is a new one for this argument.
- The code in `vertex70/` has not been read by a person.
- The clauses of the strong caps were found with the first-order model of [`small.md`](small.md), and the remarks of section 2.6 rest on experiments whose scripts are not in this repository. Nothing in the argument depends on them.
- Only the height factor $2^{-528}$ is checked. The solid is far flatter than the solids of Demaine's repository.
- Nothing is claimed here about the solids and the proofs of Demaine's repository.
- We do not know whether a convex polyhedron with fewer than 70 vertices and no net exists. With these two templates, and with the count of caps that we know how to use (at least two strong caps on a frame of four vertices), 70 is the least number.
