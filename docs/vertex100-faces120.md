# The 100-vertex solid with 120 faces

This page describes a convex polyhedron with 100 vertices and 120 faces for which, by the proof draft below, every edge unfolding overlaps; its files are in [`vertex100/faces120/`](../vertex100/faces120/). It is the 100-vertex solid of [`vertex100.md`](vertex100.md), whose 196 faces are all triangles, with the heights of 76 vertices changed by very small amounts so that 76 pairs of neighbouring triangles become coplanar. The triangles merge into quadrilaterals, pentagons and hexagons. The number of vertices does not change; the number of faces goes from 196 to 120 and the number of edges from 294 to 218.

> [!IMPORTANT]
> **Status: proof draft; the finite computation is complete.** All computer checks pass. The lemmas are those of the 100-vertex solid, read for a solid in which some neighbouring triangles are coplanar; neither the lemmas nor this reading have been checked by a person (section 7). The claim is made for one solid only.

## 1. The claim

Edge unfoldings and overlaps are defined as in [`vertex100.md`](vertex100.md), section 1; the faces are now convex polygons with 3 to 6 sides.

> **Claim (proof draft).** There is a closed convex polyhedron with rational coordinates, 100 vertices and 120 faces such that every edge unfolding of it overlaps.

Data of the solid, which we call $P$:

- 100 vertices, all of them extreme points;
- 218 edges;
- 120 faces: 58 triangles, 50 quadrilaterals, 10 pentagons and 2 hexagons;
- Euler's formula: $100 - 218 + 120 = 2$;
- all coordinates rational.

We do not claim that 120 is the least number of faces of such a solid (section 6).

## 2. Construction

### 2.1 Making an edge flat

Let $Q$ be the 100-vertex solid of [`vertex100.md`](vertex100.md): a tetrahedron $ABCD$ with two strong caps (caps 0 and 1, with 40 interior vertices each) and two weak caps (caps 2 and 3, with 8 each). A cap lies over a triangle of the tetrahedron, its *base triangle*, and each of its interior vertices has a position in the plane of the base triangle and a height above it.

Take an interior edge $e$ of a cap, the two triangles on it, and their four vertices. Moving one vertex of the cap along the normal of the base triangle changes heights only; the positions in the plane of the base triangle, and so the way the triangles look from above, stay the same. For a suitable displacement the four vertices become coplanar, the two triangles merge into a quadrilateral, and $e$ is no longer an edge of the solid. We then call $e$ a *flat edge*.

### 2.2 Many edges at once

For $P$, this is done for many edges together.

- Each flat edge gets a vertex of its own in the same cap, its *pivot*; different edges have different pivots. Only pivots move, each along the normal of the base triangle of its cap.
- For one edge, the condition that the four vertices are coplanar is that a $3 \times 3$ determinant of differences of points vanishes. The displacements in one cap are all parallel, so the terms of this determinant that contain two or three of them vanish, and the condition is linear in the displacements.
- For each cap this gives a square system of linear equations, one equation and one unknown per flat edge. It is solved in exact rationals.
- Caps 1 and 3 are the images of caps 0 and 2 under the half-turn that maps $Q$ to itself, and they get the same flat edges and pivots.

The frame $A, B, C, D$ does not move, and no other vertex than the 76 pivots moves. When flat edges share triangles, more than two triangles merge; this gives the pentagons and hexagons.

### 2.3 The solid

| Caps | Flat edges in each | Faces of each, before and after | Triangles | Quadrilaterals | Pentagons | Hexagons |
|---|---:|---|---:|---:|---:|---:|
| 0 and 1 (strong) | 31 | 81, 50 | 25 | 20 | 4 | 1 |
| 2 and 3 (weak) | 7 | 17, 10 | 4 | 5 | 1 | 0 |

- 76 edges of $Q$ are flat in $P$; the other 218 are the edges of $P$. No flat edge lies on the tetrahedron.
- The changes of height are very small. Relative to the height of the vertex above its base triangle in $Q$, they are between $2.4 \times 10^{-48}$ and $7.5 \times 10^{-21}$ in the strong caps and between $6.7 \times 10^{-6}$ and $8.9 \times 10^{-4}$ in the weak caps (values seen in double precision; they are information only). So the flat edges were nearly flat already in $Q$.
- The flat edges and their pivots are listed in [`flat.json`](../vertex100/faces120/flat.json), in the local numbering of a cap: under `strong` for caps 0 and 1, under `weak` for caps 2 and 3, each entry an edge and its pivot.

**Convexity (exact).** With rational arithmetic it is checked that the 120 polygons are the faces of the convex hull of the 100 points: for each polygon, all its vertices lie in one plane, every other vertex of the solid lies strictly on the inner side of that plane (11,564 strict sign checks), and the polygon is strictly convex; every vertex lies on three faces with independent normals; every edge lies on exactly two faces. It is also checked that the polygons are the 196 triangles of $Q$ glued along the 76 flat edges, that each of the 76 moved vertices moved along the normal of the base triangle of its cap, and that nothing else moved.

## 3. Why every edge unfolding overlaps

### 3.1 The triangulated solid

Let $T$ be the same surface as $P$, divided into the 196 triangles of $Q$; 76 pairs of neighbouring triangles of $T$ are coplanar. For a spanning tree of the graph formed by the 100 vertices and the 294 edges of $T$, cut the surface along the tree and lay the 196 triangles in the plane as in an edge unfolding; call this a *tree unfolding* of $T$. It overlaps if two distinct triangles have intersecting open interiors.

> **Reduction.** If every tree unfolding of $T$ overlaps, then every edge unfolding of $P$ overlaps.

*Proof.* The cut edges of an edge unfolding of $P$ form a spanning tree of the graph of the 100 vertices and the 218 edges of $P$. This is also a spanning tree of the graph of $T$, and it contains no flat edge. In the tree unfolding of $T$ along it, all flat edges are glued, so the triangles of one face of $P$ are laid together as that face, and the figure is the edge unfolding of $P$. By assumption two distinct triangles overlap. They cannot belong to the same face of $P$, whose triangles have disjoint interiors, so two distinct faces of $P$ overlap. ∎

The tree unfoldings of $T$ also include those that cut flat edges; these are not edge unfoldings of $P$. So what is checked is more than the claim needs.

### 3.2 The argument for the triangulated solid

For $T$ we use the argument of [`vertex100.md`](vertex100.md), sections 4 and 5, word for word, with "edge unfolding" read as "tree unfolding": $T$ has the same vertices, edges, triangles, caps, seams, designated edges and guards as $Q$, and the gluing tree, the counting on the tetrahedron, the case analysis and the two local lemmas speak only about these. What has to be checked again are the facts about coordinates:

- **Strong caps (local lemma 1).** The rim-rooted forests of the strong-cap template are the same. The clauses are new, because some clauses of $Q$ fail with the changed heights: 239 path clauses ([`paths.jsonl`](../vertex100/faces120/paths.jsonl)) and 344 leaf clauses ([`leaves.jsonl`](../vertex100/faces120/leaves.jsonl)). They leave none of the 2,247,851,612,225,363,333,449,728 rim-rooted forests (ZDD count, as for $Q$), and each of them is checked on the actual coordinates of caps 0 and 1, with the same precisions as for $Q$.
- **Weak caps (local lemma 2).** The paths of $Q$ ([`../weak-certificate.json`](../vertex100/weak-certificate.json), 143 for each cap) are checked on the actual coordinates of caps 2 and 3 of $T$, with their guards; they still overlap, and they exclude all 46,823 spanning trees of the local dual graph, as before. The second check of the weak caps is run as well.

### 3.3 Where coplanar triangles matter

The checks of the path clauses and of the weak caps lay triangles in the plane and test whether two of them overlap; coplanar neighbours need no special treatment.

The leaf clauses rest on lemmas 2 to 6 and theorem A of [`proof.md`](proof.md). Lemma 2 there assumes that the polygon of the gradients of the faces around an interior vertex is strictly convex. With coplanar triangles, two consecutive gradients around a vertex coincide. We read the lemma for the faces of $P$ around the vertex, that is, with each gradient listed once; the angle deficit of a vertex and the gradient of a face do not depend on how the faces are divided into triangles. The checker of this directory builds the gradient polygon in this way (across a flat edge the gradient is not repeated) and checks that it is strictly convex at every interior vertex of caps 0 and 1; in particular every interior vertex still lies on at least three faces. As far as we see, this is the only place in lemmas 2 to 6 and theorem A where strict convexity across an edge is used; this has not been checked by a person (section 7).

## 4. What the computer checks

`make vertex100-faces120` runs [`verify.py`](../vertex100/faces120/verify.py), which prints, in order:

1. one line saying that the solid is rebuilt exactly from the 100-vertex solid and `flat.json`, with the SHA-256 of the decompressed `solid.json.gz`;
2. one line with the counts of section 2.3: 100 extreme vertices, 218 edges, 120 faces by number of sides, 11,564 strict sign checks, 76 flat edges, 76 moved vertices;
3. one line saying that the 196 triangles form the four caps of the 100-vertex solid, with the same seams and guards, and that no flat edge is a seam;
4. one line with the number of rim-rooted forests and the result of the cover: 239 path edge sets and 344 leaf clauses leave 0 forests;
5. one line of JSON for each strong cap with the numbers of path and leaf clauses, the lists of failed ones (both empty) and the precisions, followed by one line saying that the clauses of both strong caps are verified;
6. one line of JSON for each weak cap, as for the 100-vertex solid, and one line for each weak cap with the result of the second check;
7. a last line saying that all local conditions are verified on the triangulated solid.

The precisions are those of [`vertex100.md`](vertex100.md), section 5: 3072-bit intervals for the path clauses, coordinates at 6144 bits and 4096-bit intervals for the leaf clauses with the heights written as $2^{-512} H$, and 4096-bit intervals for the weak caps. Only the height factor $2^{-528}$ of the 100-vertex solid is checked.

The hull check is the one of [`../verify.py`](../vertex100/verify.py), which accepts polygonal faces. The check of the strong caps follows [`../strong.py`](../vertex100/strong.py) and [`../chart.py`](../vertex100/chart.py), with the gradient polygons built as in section 3.3. The checks of the weak caps are [`../weak.py`](../vertex100/weak.py) and [`../recheck_weak.py`](../vertex100/recheck_weak.py), unchanged.

## 5. Running the check

Needed: what `make vertex100` needs (Python 3.11 or newer with `python-flint`, and the tools built by `make build`; see the [README](../README.md)). From the repository root:

```sh
make build
```

```sh
make vertex100-faces120
```

The second command takes about 30 seconds on our machine. The Python interpreter is set by the variable `PY100`, as for `make vertex100`. The checks are assertions, so Python must not be run with `-O`.

[`flatten.py`](../vertex100/faces120/flatten.py), run by itself, rebuilds the solid from [`../solid.json.gz`](../vertex100/solid.json.gz) and `flat.json` and compares it with the decompressed [`solid.json.gz`](../vertex100/faces120/solid.json.gz) byte for byte.

Files, all in [`vertex100/faces120/`](../vertex100/faces120/):

| Path | Contents |
|---|---|
| `flat.json` | The flat edges and their pivots (section 2.3) |
| `flatten.py` | The linear systems of section 2.2; rebuilding the solid |
| `solid.json.gz` | The 100 rational coordinates; `polygons` are the 120 faces, `facets` (and `faces`) the 196 triangles, `flat_edges` the 76 flat edges; the faces and vertices of each cap as in the 100-vertex solid |
| `paths.jsonl`, `leaves.jsonl` | The path and leaf clauses of the strong caps (section 3.2) |
| `verify.py` | The checks of section 4 |
| `search.py` | The search of section 6 (not part of the argument) |

## 6. How the flat edges were found

`make vertex100-faces120-search` runs [`search.py`](../vertex100/faces120/search.py). It is not part of the argument: the checks of section 4 do not depend on how `flat.json` and the clauses were found.

The search is greedy, first in a weak cap, then in a strong cap. It tries to add one flat edge with one more pivot, for every interior edge that is not yet flat and every vertex that could be its pivot. A candidate is kept if the linear system has a solution, the solid stays convex, the merged faces are strictly convex polygons, and the local conditions still hold: in a weak cap the saved paths, in a strong cap the current clauses or, if some of them fail, clauses proposed again by the first-order model of [`small.md`](small.md) (`fo_zdd`) and then checked on the actual coordinates. It stops when no edge can be added. With 6 processes it takes about a quarter of an hour and writes the files of this directory again.

- In the last round for the strong cap, 801 candidates were tried: 792 failed on the geometry (no solution, not convex, or a merged face that is not a strictly convex polygon), and for 9 the first-order model found rim-rooted forests without overlap. So some edges cannot be made flat in this way without, as far as the model shows, giving the cap a forest along which it unfolds without overlap.
- **120 is not a minimum.** It is where this greedy search stopped. Each flat edge uses the height of one interior vertex, so this method cannot give more than 96 flat edges, that is, fewer than 100 faces. We did not try to move the vertices in the plane of the base triangles.

## 7. What is not done

- Everything listed in [`vertex100.md`](vertex100.md), section 8, applies here as well: the local lemmas and their application, the overlap lemma for leaves of [`proof.md`](proof.md), the argument on the tetrahedron, the code, and the trust in the ZDD tool have not been checked by a person.
- The reading of the argument for a solid with coplanar neighbouring triangles (sections 3.1 to 3.3) has not been checked by a person: the reduction, the use of the argument of the 100-vertex solid for tree unfoldings of the triangulated solid, and the reading of lemma 2 of [`proof.md`](proof.md) with each gradient listed once.
- The code in `vertex100/faces120/` has not been read by a person.
- The clauses of the strong caps were found with the first-order model. The model is not part of the argument, and nothing about it is claimed here.
- Only the height factor $2^{-528}$ is checked.
- We do not know the least number of faces of a convex polyhedron with no net, nor whether 100 vertices can be kept with fewer than 120 faces.
