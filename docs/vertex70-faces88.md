# The 70-vertex solid with 88 faces

This page describes a convex polyhedron with 70 vertices and 88 faces for which, by the proof draft below, every edge unfolding overlaps; its files are in [`vertex70/faces88/`](../vertex70/faces88/). It is the 70-vertex solid of [`vertex70.md`](vertex70.md), whose 136 faces are all triangles, with the heights of 48 vertices changed so that 48 pairs of neighbouring triangles become coplanar. The triangles merge into quadrilaterals and pentagons. The number of vertices does not change; the number of faces goes from 136 to 88 and the number of edges from 204 to 156. The method is that of the 100-vertex solid with 120 faces ([`vertex100-faces120.md`](vertex100-faces120.md)), and this page follows that one. The cap templates of the 70-vertex solid are due to Erik D. Demaine ([`vertex70.md`](vertex70.md), section 6).

> [!IMPORTANT]
> **Status: proof draft; the finite computation is complete.** All computer checks pass. The lemmas are those of the 70-vertex solid, read for a solid in which some neighbouring triangles are coplanar; neither the lemmas nor this reading have been checked by a person (section 7). The claim is made for one solid only.

> [!NOTE]
> Since version 1.0.0 the same solid has a proof that does not use these lemmas: [`vertex70-faces88-whole.md`](vertex70-faces88-whole.md) checks the whole solid by listing overlapping paths of faces and counting spanning trees, and everything it rests on has been checked by a person. The argument of this page stays a proof draft.

## 1. The claim

Edge unfoldings and overlaps are defined as in [`vertex100.md`](vertex100.md), section 1; the faces are now convex polygons with 3 to 5 sides.

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates, 70 vertices and 88 faces such that every edge unfolding of it overlaps.

Data of the solid, which we call $P$:

- 70 vertices, all of them extreme points;
- 156 edges;
- 88 faces: 48 triangles, 32 quadrilaterals and 8 pentagons;
- Euler's formula: $70 - 156 + 88 = 2$;
- all coordinates rational.

We do not claim that 88 is the least number of faces of such a solid (section 6).

## 2. Construction

### 2.1 Making an edge flat

Let $Q$ be the 70-vertex solid of [`vertex70.md`](vertex70.md): a tetrahedron $c\, r_1 r_2\, d$ with two strong caps (caps 0 and 1, with 25 interior vertices each) and two weak caps (caps 2 and 3, with 8 each). A cap lies over a triangle of the tetrahedron, its *base triangle*, and each of its interior vertices has a position in the plane of the base triangle and a height above it.

Take an interior edge $e$ of a cap, the two triangles on it, and their four vertices. Moving one vertex of the cap along the normal of the base triangle changes heights only; the positions in the plane of the base triangle, and so the way the triangles look from above, stay the same. For a suitable displacement the four vertices become coplanar, the two triangles merge into a quadrilateral, and $e$ is no longer an edge of the solid. We then call $e$ a *flat edge*.

### 2.2 Many edges at once

For $P$, this is done for many edges together.

- Each flat edge gets a vertex of its own in the same cap, its *pivot*; different edges have different pivots. Only pivots move, each along the normal of the base triangle of its cap.
- For one edge, the condition that the four vertices are coplanar is that a $3 \times 3$ determinant of differences of points vanishes. The displacements in one cap are all parallel, so the terms of this determinant that contain two or three of them vanish, and the condition is linear in the displacements.
- For each cap this gives a square system of linear equations, one equation and one unknown per flat edge. It is solved in exact rationals.
- Caps 1 and 3 are the images of caps 0 and 2 under the half-turn that maps $Q$ to itself, and they get the same flat edges and pivots.

The frame $c, r_1, r_2, d$ does not move, and no other vertex than the 48 pivots moves. When flat edges share triangles, more than two triangles merge; this gives the pentagons.

### 2.3 The solid

| Caps | Flat edges in each | Faces of each, before and after | Triangles | Quadrilaterals | Pentagons |
|---|---:|---|---:|---:|---:|
| 0 and 1 (strong) | 17 | 51, 34 | 20 | 11 | 3 |
| 2 and 3 (weak) | 7 | 17, 10 | 4 | 5 | 1 |

- 48 edges of $Q$ are flat in $P$; the other 156 are the edges of $P$. No flat edge lies on the tetrahedron.
- Relative to the height of the vertex above its base triangle in $Q$, the changes of height are between $1.3 \times 10^{-41}$ and $6.3 \times 10^{-6}$ in the strong caps and between $1.6 \times 10^{-2}$ and $0.57$ in the weak caps (values seen in double precision; they are information only). So in the strong caps the flat edges were nearly flat already in $Q$, while the heights of the weak caps change considerably; the checks of section 4 are made on the changed coordinates.
- In the solid with 88 faces, 52 vertices have degree 3.
- The flat edges and their pivots are listed in [`flat.json`](../vertex70/faces88/flat.json), in the local numbering of a cap: under `strong` for caps 0 and 1, under `weak` for caps 2 and 3, each entry an edge and its pivot.

**Convexity (exact).** With rational arithmetic it is checked that the 88 polygons are the faces of the convex hull of the 70 points: for each polygon, all its vertices lie in one plane, every other vertex of the solid lies strictly on the inner side of that plane (5,848 strict sign checks), and the polygon is strictly convex; every vertex lies on three faces with independent normals; every edge lies on exactly two faces. It is also checked that the polygons are the 136 triangles of $Q$ glued along the 48 flat edges, that each of the 48 moved vertices moved along the normal of the base triangle of its cap, and that nothing else moved.

## 3. Why every edge unfolding overlaps

### 3.1 The triangulated solid

Let $T$ be the same surface as $P$, divided into the 136 triangles of $Q$; 48 pairs of neighbouring triangles of $T$ are coplanar. For a spanning tree of the graph formed by the 70 vertices and the 204 edges of $T$, cut the surface along the tree and lay the 136 triangles in the plane as in an edge unfolding; call this a *tree unfolding* of $T$. It overlaps if two distinct triangles have intersecting open interiors.

> **Reduction.** If every tree unfolding of $T$ overlaps, then every edge unfolding of $P$ overlaps.

*Proof.* The cut edges of an edge unfolding of $P$ form a spanning tree of the graph of the 70 vertices and the 156 edges of $P$. This is also a spanning tree of the graph of $T$, and it contains no flat edge. In the tree unfolding of $T$ along it, all flat edges are glued, so the triangles of one face of $P$ are laid together as that face, and the figure is the edge unfolding of $P$. By assumption two distinct triangles overlap. They cannot belong to the same face of $P$, whose triangles have disjoint interiors, so two distinct faces of $P$ overlap. ∎

The tree unfoldings of $T$ also include those that cut flat edges; these are not edge unfoldings of $P$. So what is checked is more than the claim needs.

### 3.2 The argument for the triangulated solid

For $T$ we use the argument of [`vertex70.md`](vertex70.md), section 3 (which is that of [`vertex100.md`](vertex100.md), sections 4 and 5), with "edge unfolding" read as "tree unfolding": $T$ has the same vertices, edges, triangles, caps, seams, designated edges and guards as $Q$, and the gluing tree, the counting on the tetrahedron, the case analysis and the two local lemmas speak only about these. What has to be checked again are the facts about coordinates:

- **Strong caps (local lemma 1).** The rim-rooted forests of the strong-cap template are the same. The clauses are new, because some clauses of $Q$ fail with the changed heights: 118 path clauses ([`paths.jsonl`](../vertex70/faces88/paths.jsonl)) and 359 leaf clauses ([`leaves.jsonl`](../vertex70/faces88/leaves.jsonl)). They leave none of the 1,685,848,191,816,256 rim-rooted forests (ZDD count, as for $Q$), and each of them is checked on the actual coordinates of caps 0 and 1, with the same precisions as for $Q$.
- **Weak caps (local lemma 2).** The paths of $Q$ ([`../weak-certificate.json`](../vertex70/weak-certificate.json), 151 for each cap) are checked on the actual coordinates of caps 2 and 3 of $T$, with their guards; they still overlap, and they exclude all 63,800 spanning trees of the local dual graph, as before. The second check of the weak caps is run as well.

### 3.3 Where coplanar triangles matter

The checks of the path clauses and of the weak caps lay triangles in the plane and test whether two of them overlap; coplanar neighbours need no special treatment.

The leaf clauses rest on lemmas 2 to 6 and theorem A of [`proof.md`](proof.md). Lemma 2 there assumes that the polygon of the gradients of the faces around an interior vertex is strictly convex. With coplanar triangles, two consecutive gradients around a vertex coincide. We read the lemma for the faces of $P$ around the vertex, that is, with each gradient listed once; the angle deficit of a vertex and the gradient of a face do not depend on how the faces are divided into triangles. The checker of this directory builds the gradient polygon in this way (across a flat edge the gradient is not repeated) and checks that it is strictly convex at every interior vertex of caps 0 and 1; in particular every interior vertex still lies on at least three faces. As far as we see, this is the only place in lemmas 2 to 6 and theorem A where strict convexity across an edge is used; this has not been checked by a person (section 7).

## 4. What the computer checks

`make vertex70-faces88` runs [`verify.py`](../vertex70/faces88/verify.py), which prints, in order:

1. one line saying that the solid is rebuilt exactly from the 70-vertex solid and `flat.json`, with the SHA-256 of the decompressed `solid.json.gz`;
2. one line with the counts of section 2.3: 70 extreme vertices, 156 edges, 88 faces by number of sides, 5,848 strict sign checks, 48 flat edges, 48 moved vertices;
3. one line saying that the 136 triangles form the four caps of the 70-vertex solid, with the same seams and guards, and that no flat edge is a seam;
4. one line with the number of rim-rooted forests and the result of the cover: 118 path edge sets and 359 leaf clauses leave 0 forests;
5. one line of JSON for each strong cap with the numbers of path and leaf clauses, the lists of failed ones (both empty) and the precisions, followed by one line saying that the clauses of both strong caps are verified;
6. one line of JSON for each weak cap, as for the 70-vertex solid, and one line for each weak cap with the result of the second check;
7. a last line saying that all local conditions are verified on the triangulated solid.

The precisions are those of [`vertex100.md`](vertex100.md), section 5: 3072-bit intervals for the path clauses, coordinates at 6144 bits and 4096-bit intervals for the leaf clauses with the heights written as $2^{-512} H$, and 4096-bit intervals for the weak caps. Only the height factor $2^{-528}$ of the 70-vertex solid is checked.

The hull check is the one of [`../verify.py`](../vertex70/verify.py), which accepts polygonal faces. The check of the strong caps follows [`../strong.py`](../vertex70/strong.py) and [`../chart.py`](../vertex70/chart.py), with the gradient polygons built as in section 3.3. The checks of the weak caps are [`../weak.py`](../vertex70/weak.py) and [`../recheck_weak.py`](../vertex70/recheck_weak.py), unchanged.

## 5. Running the check

Needed: what `make vertex70` needs (Python 3.11 or newer with `python-flint`, and the tools built by `make build`; see the [README](../README.md)). From the repository root:

```sh
make build
```

```sh
make vertex70-faces88
```

The second command takes about 20 seconds on our machine. The Python interpreter is set by the variable `PY100`, as for `make vertex100`. The checks are assertions, so Python must not be run with `-O`.

[`flatten.py`](../vertex70/faces88/flatten.py), run by itself, rebuilds the solid from [`../solid.json.gz`](../vertex70/solid.json.gz) and `flat.json` and compares it with the decompressed [`solid.json.gz`](../vertex70/faces88/solid.json.gz) byte for byte.

Files, all in [`vertex70/faces88/`](../vertex70/faces88/):

| Path | Contents |
|---|---|
| `flat.json` | The flat edges and their pivots (section 2.3) |
| `flatten.py` | The linear systems of section 2.2; rebuilding the solid |
| `solid.json.gz` | The 70 rational coordinates; `polygons` are the 88 faces, `facets` (and `faces`) the 136 triangles, `flat_edges` the 48 flat edges; the faces and vertices of each cap as in the 70-vertex solid |
| `paths.jsonl`, `leaves.jsonl` | The path and leaf clauses of the strong caps (section 3.2) |
| `verify.py` | The checks of section 4 |
| `search.py` | The search of section 6 (not part of the argument) |

## 6. How the flat edges were found

`make vertex70-faces88-search` runs [`search.py`](../vertex70/faces88/search.py). It is not part of the argument: the checks of section 4 do not depend on how `flat.json` and the clauses were found.

The search is greedy, first in a weak cap, then in a strong cap. It tries to add one flat edge with one more pivot, for the interior edges that are not yet flat and the vertices that could be their pivots. A candidate is kept if the linear system has a solution, the solid stays convex, the merged faces are strictly convex polygons, and the local conditions still hold: in the weak caps the saved paths, in a strong cap the current clauses or, if some of them fail, clauses proposed again by the first-order model of [`small.md`](small.md) (`fo_zdd`) and then checked on the actual coordinates. Unlike the search of the solid with 120 faces, it tries the candidates one at a time in a random order given by a seed, and repeats passes over the candidates until no edge can be added. With one process it takes about ten minutes and writes the files of this directory again.

- The stored solid is the result of the seed 1: 17 flat edges in a strong cap and 7 in a weak cap. The seeds 2 to 6 gave 16, 17, 17, 17 and 17 in a strong cap and always 7 in a weak cap; trying the candidates in sorted order gave 16 and 7, that is, 90 faces.
- In the last pass for the strong cap (seed 1), 428 candidates were tried: 422 failed on the geometry (no solution, not convex, or a merged face that is not a strictly convex polygon), and for 6 the first-order model found rim-rooted forests without overlap. In the last pass for the weak cap, all 17 candidates failed on the geometry.
- **88 is not a minimum.** It is where these searches stopped. Each flat edge uses the height of one interior vertex, so this method cannot give more than 66 flat edges, that is, fewer than 70 faces; and an edge at a vertex of degree 3 cannot be made flat without losing that vertex. We did not try to move the vertices in the plane of the base triangles.

## 7. What is not done

- Everything listed in [`vertex70.md`](vertex70.md), section 7, and in [`vertex100.md`](vertex100.md), section 8, applies here as well: the local lemmas and their application, the overlap lemma for leaves of [`proof.md`](proof.md), the argument on the tetrahedron, the code, and the trust in the ZDD tool have not been checked by a person.
- The reading of the argument for a solid with coplanar neighbouring triangles (sections 3.1 to 3.3) has not been checked by a person: the reduction, the use of the argument of the 70-vertex solid for tree unfoldings of the triangulated solid, and the reading of lemma 2 of [`proof.md`](proof.md) with each gradient listed once.
- The code in `vertex70/faces88/` has not been read by a person.
- The clauses of the strong caps were found with the first-order model. The model is not part of the argument, and nothing about it is claimed here.
- Only the height factor $2^{-528}$ is checked.
- We do not know the least number of faces of a convex polyhedron with no net, nor whether 70 vertices can be kept with fewer than 88 faces.
