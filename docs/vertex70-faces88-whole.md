# The 70-vertex solid with 88 faces has no net: a check of the whole solid

This page proves, with the help of a computer, that one convex polyhedron with 70 vertices and 88 faces has no net: every edge unfolding of it overlaps. The solid is the one of [`vertex70-faces88.md`](vertex70-faces88.md); its coordinates are in [`vertex70/faces88/solid.json.gz`](../vertex70/faces88/solid.json.gz). The argument of that page divides the solid into four caps and needs lemmas about caps that no person has checked. The argument of this page does not divide the solid and does not use those lemmas. It is the method of the paper

> T. Shiota, Y. Enomoto, M. Gorobe, T. Horiyama, T. Kamata, T. Saitoh and R. Uehara, *The Number of Non-overlapping Unfoldings in Convex Polyhedra*, Proceedings of the 37th Canadian Conference on Computational Geometry (CCCG 2025), <https://cccg-wads-2025.eecs.yorku.ca/cccg-papers/4B1.pdf>,

applied to the whole solid: list paths of faces whose two end faces overlap when the path is unfolded, and count, with a ZDD, the spanning trees of the graph of the solid that avoid all of them. The count is 0. The files are in [`vertex70/faces88/whole/`](../vertex70/faces88/whole/).

> [!IMPORTANT]
> **Status: proved, with the help of a computer.** The claim rests on five things (section 3). Each of them has been checked by a person; section 7 says who checked what, and what "checked" means for the two computations. The claim is made for one solid only, at the height factor $2^{-528}$.

## 1. The claim

An *edge unfolding* of a convex polyhedron cuts its surface along edges so that it opens into one flat piece, with every face in one piece. It *overlaps* if two different faces have a common interior point in the plane. A *net* is an edge unfolding that does not overlap.

> **Theorem.** Let $P$ be the convex hull of the 70 points of `vertex70/faces88/solid.json.gz`. Then $P$ is a convex polyhedron with 70 vertices, 156 edges and 88 faces (48 triangles, 32 quadrilaterals and 8 pentagons), and every edge unfolding of $P$ overlaps.

All coordinates are rational. The SHA-256 of the file is `49be7923bd9b7581291e0e9ea776fd98e4cc36bd8895d1335bebc569927fa1a5`.

## 2. The method

Two facts of the paper are used. We state them for $P$.

- **Lemma 1 of the paper.** The edges cut by an edge unfolding of $P$ form a spanning tree of the graph of $P$ (70 vertices, 156 edges).
- **Lemma 3 of the paper.** Let $f_0, f_1, \dots, f_k$ be a path of faces, each sharing an edge with the next, and unfold it by turning each face about the edge it shares with the one before, into the plane of $f_0$. If an edge unfolding of $P$ cuts none of these $k$ shared edges, then it contains this unfolded path as it is. So if $f_0$ and $f_k$ overlap in the unfolded path, the edge unfolding overlaps.

The proof has three steps.

1. $P$ is a convex polyhedron whose faces are exactly the 88 polygons of the file (section 4).
2. A list of 107,706 paths of faces is given. For every path of the list, the interiors of its two end faces have a common point when the path is unfolded (section 5).
3. Every spanning tree of the graph of $P$ leaves all shared edges of at least one listed path uncut (section 6).

By Lemma 1 the cut edges of an edge unfolding form a spanning tree; by step 3 it leaves a listed path uncut; by Lemma 3 and step 2 it overlaps.

The list of paths does not have to be complete, and its paths do not have to be minimal. A missing path could only make the count of step 3 larger than 0. Since the count is 0, nothing is missing that matters.

## 3. What the claim rests on

| | Statement | How it is established | Checked by a person |
|---|---|---|---|
| 1 | $P$ is a convex polyhedron with exactly the 70 vertices, 156 edges and 88 faces of the file | exact rational computation (`convex.py`) and the proof of section 4 | T. Kamata, 2026-12-09 |
| 2 | The edges cut by an edge unfolding of $P$ form a spanning tree of its graph | Lemma 1 of the paper | known; peer-reviewed paper |
| 3 | An unfolding that cuts no shared edge of a path contains the unfolded path | Lemma 3 of the paper | peer-reviewed paper |
| 4 | The end faces of each of the 107,706 listed paths overlap | interval arithmetic with 4096 bits (`certify.py`, section 5) | output seen and script read by T. Shiota, 2026-12-09 |
| 5 | Every spanning tree leaves a listed path uncut | the program of the paper (`count.py`, section 6) | output seen and script read by T. Shiota, 2026-12-09 |

## 4. The solid is a convex polyhedron

Let $S$ be the set of the 70 points and $H = \operatorname{conv}(S)$. The file also gives 88 polygons, each as a cycle of points.

### 4.1 What is computed

[`vertex70/faces88/whole/convex.py`](../vertex70/faces88/whole/convex.py) checks the following with exact rational arithmetic (Python's `Fraction`; about one second). It was written for this purpose and does not use the checker of [`vertex70-faces88.md`](vertex70-faces88.md).

1. The 70 points are pairwise distinct.
2. For every polygon: it has at least 3 distinct vertices; they lie on one plane $\pi_i$; every other point of $S$ lies strictly on one side of $\pi_i$. These are 5,848 strict signs.
3. Every polygon is strictly convex in its plane: for each of its sides, all its other vertices lie strictly to the left, seen from outside. So the cycle is a simple convex polygon with no three vertices on a line.
4. Every side belongs to exactly two polygons, which run along it in opposite directions. There are 156 sides.
5. The polygons around every point form one cycle; the dual graph is connected; $70 - 156 + 88 = 2$.
6. Every point is a vertex of some polygon.
7. (Not needed for the proof.) The 136 triangles of the file divide the polygons, each polygon with $m$ vertices into $m - 2$ triangles, and the 48 flat edges of the file are exactly the sides of triangles that are not sides of polygons.

### 4.2 From the checks to the statement

This is the proof of T. Kamata's note on the convexity of the solid, put into English. Write $Q_i$ for the $i$-th polygon and $F_i$ for the convex hull of its vertices.

*Every polygon is a face of $H$.* By check 2 the plane $\pi_i$ is a supporting plane of $H$. The points of $S$ on $\pi_i$ are the vertices of $Q_i$ and no others, so $\pi_i \cap H = F_i$. By check 3, $F_i$ is a convex polygon of dimension 2 whose vertices are exactly the vertices of $Q_i$. So $F_i$ is a face of $H$. The other points lie off $\pi_i$, so $H$ has dimension 3. The vertices of a face are vertices of $H$, so by check 6 every point of $S$ is a vertex of $H$.

*The polygons cover the boundary of $H$.* Let $\Sigma = \bigcup F_i$; then $\Sigma \subset \partial H$. By checks 4 and 5, $\Sigma$ is a connected closed surface without boundary: every side belongs to exactly two polygons (check 4), and the polygons around every vertex form one cycle (check 5). Now $\partial H$ is a 2-sphere. $\Sigma$ is a closed subset of it and at the same time a 2-manifold without boundary, so by invariance of domain it is also open in $\partial H$. Since $\partial H$ is connected, $\Sigma = \partial H$.

*There are no other faces.* A face $G$ of $H$ has dimension 2 and lies in $\partial H = \bigcup F_i$. It is covered by finitely many $F_i$, so some $F_i$ meets the relative interior of $G$ in a set of dimension 2. There the plane of $G$ and $\pi_i$ coincide, so $G = \pi_i \cap H = F_i$. The sets of points on the planes $\pi_i$ differ from polygon to polygon, so different $i$ give different faces.

*Edges.* An edge of $H$ is the intersection of two neighbouring faces. Conversely, a side shared by two polygons is the intersection of two faces on different planes, so it is an edge of $H$. Hence the edges of $H$ are exactly the 156 sides of the polygons.

($70 - 156 + 88 = 2$ is not used in the proof; it was computed as a confirmation.)

So $P = H$ has the 70 points as its vertices, the 156 sides as its edges and the 88 polygons as its faces, and the graph of $P$ that step 3 uses is the graph of these sides.

### 4.3 The checker rejects wrong data

`convex.py` was run on data spoiled on purpose, and it failed every time: the heights of the points of a cap multiplied by $1 + 2^{-40}$ (three choices of cap), a point moved half way to the centroid, one polygon left out, one polygon reversed, a quadrilateral given as two triangles in its plane, the vertices of a pentagon in the order of a star, and the solid given as its 136 triangles.

## 5. The paths and their overlaps

### 5.1 The list

[`vertex70/faces88/whole/paths.jsonl.gz`](../vertex70/faces88/whole/paths.jsonl.gz) has 107,706 lines. A line gives a path of 4 to 26 faces and the edges it crosses. The SHA-256 of the unpacked list is `6881642017fa03f4d89675681b87813fdb35f7fa21fd122dde555ca77c08e52b`.

| Faces | Paths | Faces | Paths | Faces | Paths | Faces | Paths |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 64 | 10 | 118 | 16 | 3,038 | 22 | 11,804 |
| 5 | 110 | 11 | 164 | 17 | 6,486 | 23 | 5,672 |
| 6 | 128 | 12 | 274 | 18 | 12,144 | 24 | 2,606 |
| 7 | 84 | 13 | 482 | 19 | 18,488 | 25 | 1,572 |
| 8 | 84 | 14 | 804 | 20 | 21,866 | 26 | 1,238 |
| 9 | 84 | 15 | 1,492 | 21 | 18,904 | | |

The list was found by a search in the private working repository: a depth-first enumeration, in the manner of rotational unfolding, of the paths of at most 26 faces whose end faces overlap and none of whose proper subpaths has overlapping end faces. It visited 1,012,514,992 nodes (55.5 core-hours) and used floating-point numbers of 3072 bits, not intervals. That search is not part of the argument and its program is not in this repository: the argument uses only that the listed paths overlap, and that is checked again, path by path, in 5.2. There are certainly overlapping paths with more than 26 faces; they are not needed.

The edges of a line are numbered as in the solid divided into its 136 triangles (204 edges, of which 48 are flat). [`numbering.py`](../vertex70/faces88/whole/numbering.py) reproduces this numbering; `certify.py` and `count.py` translate it to the 156 edges of $P$ and check that no path crosses a flat edge.

### 5.2 The check with intervals

[`vertex70/faces88/whole/certify.py`](../vertex70/faces88/whole/certify.py) treats every path as follows, with interval arithmetic of 4096 bits (`mpmath.iv`).

- It checks that the path is a simple path of the dual graph of $P$ and that consecutive faces share the stated edge.
- It places the faces of the path in the plane of the first face, with intervals for all coordinates.
- It takes a rational point $w$ of that plane, a triangle of the first face and a triangle of the last face (the faces are divided into triangles exactly), and checks that the six orientations of $w$ against the sides of the two triangles are intervals above 0. Then $w$ is an interior point of both end faces.

The point $w$ and the two triangles are chosen by a computation that is not rigorous (midpoints of intervals); only the six interval signs count, so no rounded decision enters.

The faces are placed in two different ways, and a path counts only when both succeed: by rotations in space about the shared edges, and by giving every face its own orthonormal frame and joining the frames by rotations in the plane. The placement code, the exact triangulation and the two routes are those of [`mope_enum/`](../vertex70/faces88/whole/mope_enum/), five modules copied unchanged from T. Shiota's repository UnunfoldablePolyhedra ([PROVENANCE.md](../PROVENANCE.md)); their comments are in Japanese. That code looks for a witness point with 60 digits, which is not enough here, since the overlaps of this solid are as shallow as $2^{-1320}$; so `certify.py` has its own search for $w$ with 4096 bits. The decision is made by intervals in both routes.

Result: **107,706 of 107,706 paths are certified, in both routes.** The least lower bound of an orientation is $2^{-1320}$ (for 95,098 paths the least one lies between $2^{-1200}$ and $2^{-1000}$); the greatest width of an interval is $2^{-3889}$. So there are more than 2,500 bits between the two.

What is checked is that the interiors of the two end faces meet. That the paths are minimal is not checked, because Lemma 3 does not need it.

As a test of the checker, 12 paths were spoiled by dropping their first or last face; none of the 12 was certified. For one of them the search found a point that looked like a witness in ordinary arithmetic, and the interval test rejected it.

## 6. The count

[`vertex70/faces88/whole/count.py`](../vertex70/faces88/whole/count.py) writes the graph of $P$ (70 vertices, 156 edges) and, for every listed path, the set of edges it crosses, and calls `spanning_tree_zdd` of [CountingNonoverlappingUnfoldings](https://github.com/ShiotaTakumi/CountingNonoverlappingUnfoldings), the program of the paper, unchanged (`make deps` fetches and builds it at a fixed commit). The program builds the ZDD of all spanning trees, each as its set of cut edges, and removes, for every path, the trees that cut none of its edges.

- Spanning trees: 5,032,155,199,872,888,255,013,095,772,569,600. `count.py` also computes this number by the matrix-tree theorem with exact integers, and the two agree.
- After removing the trees that leave one of the 107,706 paths uncut: **0 remain.**

The same count was made in three ways, all with the result 0.

| Program | Graph | Where |
|---|---|---|
| `spanning_tree_zdd`, commit `5cac995` (built 2026-02-21) | $P$, 156 edges | private working repository, 2026-12-09 |
| `spanning_tree_zdd`, commit `d77be67` (the one `make deps` fetches) | $P$, 156 edges | this repository, 2026-12-09 |
| a ZDD loop of the private working repository | the solid divided into 136 triangles, 204 edges, the 48 flat edges never cut | private working repository, 2026-12-09 |

In the third way the paths were added in the order of their number of faces, and the count was read after every 1,000 paths: it reached 0 between the 104,000th and the 105,000th path. The paths with 25 faces begin at the 104,897th, so the 1,238 paths with 26 faces are not needed. With only the 1,110 paths of at most 12 faces, 2,174,158,139,122,731,029,087,228 trees remain; the first and the third way agree on this number as well.

## 7. Who checked what

An AI assistant (Claude) took part in this work. This section says where, and what people did.

- **Statement 1 (convexity).** `convex.py` and the proof of 4.2 were written by an AI assistant working with T. Kamata. T. Kamata confirmed the proof on 2026-12-09. `convex.py` was run again on T. Shiota's machine, on the same file, with the same result.
- **Statements 2 and 3 (the lemmas).** They are Lemmas 1 and 3 of the paper cited above, which is peer-reviewed; both authors of this repository are among its authors.
- **Statements 4 and 5 (the computations).** The programs that decide are not new: `mope_enum` is code of T. Shiota's repository UnunfoldablePolyhedra, and `spanning_tree_zdd` is the program of the paper. What the AI assistant wrote are the two scripts that hand the solid and the list to these programs, `certify.py` and `count.py`, and it ran the commands. T. Shiota saw the outputs of the runs in the private working repository on 2026-12-09, with one exception: the last line of the count with all 107,706 paths (`remaining 0`) came after he had looked, and was reported to him. He read the two scripts on the same day (about 300 lines together). The scripts of this repository differ from the ones he read in the places of the files, in comments, in reading the list from a packed file, and in the form of the summary they write; the parts that load the solid, translate the numbering, place the faces and test the signs are the same, line for line.
- **The list of paths** was produced by a search program written with the AI assistant. Nothing rests on it (5.1).

## 8. What is trusted

- Lemmas 1 and 3 of the paper.
- The code of `mope_enum/` (placing the faces, dividing them into triangles) and the interval arithmetic of mpmath. The two routes of 5.2 share the interval arithmetic and the triangulation, not the placement.
- `spanning_tree_zdd` and TdZdd. The number of spanning trees is confirmed by the matrix-tree theorem; the removal of trees is not confirmed by a second program of other authors.
- That `certify.py` and `count.py` hand over the data correctly. Two mistakes they could make are excluded by checks inside them: `certify.py` checks that every path is a path of the dual graph of $P$ across the stated edges, and `count.py` checks that the edges it writes are exactly the sides of the 88 polygons.
- Python's integers and fractions.

## 9. What is not claimed

- Nothing is claimed for other height factors. The solid is one fixed set of rational points.
- We do not claim that 70 is the least number of vertices, or 88 the least number of faces, of a convex polyhedron with no net.
- The solid is extremely flat: its caps rise above the faces of a tetrahedron by about $2^{-528}$ of its size.
- The two cap templates of the solid are due to Erik D. Demaine ([`vertex70.md`](vertex70.md), section 1). What is ours is the arrangement of the caps, the flat edges, and this check. Nothing is claimed here about the solids and the proofs of his repository.
- The argument through caps of [`vertex70-faces88.md`](vertex70-faces88.md), and everything else in this repository, remains a proof draft. This page does not make those lemmas checked.
- The method does not scale without change: the list was cut off at 26 faces because the search grows fast with the length, and it happened to suffice for this solid.

## 10. Running the check

Needed: Python 3.11 or newer with [mpmath](https://pypi.org/project/mpmath/) (tested with Python 3.12.0 and mpmath 1.3.0), and for the count the program built by `make deps`.

```bash
make vertex70-faces88-convex
```

```bash
make vertex70-faces88-whole-certify
```

```bash
make vertex70-faces88-whole-count
```

`make vertex70-faces88-whole` runs the three. With [uv](https://docs.astral.sh/uv/), add `PYWHOLE="uv run --python 3.12 --with mpmath python"`.

| Command | Checks | Time here |
|---|---|---|
| `make vertex70-faces88-convex` | statement 1 (section 4.1) | 1 s |
| `make vertex70-faces88-whole-certify` | statement 4: writes `certify.json`, and the record of every path (triangles, the point $w$, margins) to `build/faces88-whole/certify.jsonl.gz` | 11 min on 28 cores (about 5 core-hours) |
| `make vertex70-faces88-whole-count` | statement 5: writes `count.json` | 14 min |

"Here" is a Mac with 28 cores (Apple M3 Ultra). `certify.py` takes the number of processes and the number of bits as optional arguments. Both commands end with an error if a path is not certified or if a tree remains. The two summaries were written by these commands on 2026-12-09 and are kept in the repository; a new run writes the same bytes.
