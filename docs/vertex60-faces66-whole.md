# The 60-vertex solid with 66 faces has no net: a check of the whole solid

This page proves, with the help of a computer, that one convex polyhedron with 60 vertices and 66 faces has no net: every edge unfolding of it overlaps. The method, the lemmas and the programs are those of [`vertex62-faces78-whole.md`](vertex62-faces78-whole.md) (a solid with 62 vertices and 78 faces) and of [`vertex70-faces88-whole.md`](vertex70-faces88-whole.md) (70 vertices and 88 faces); this page says what is the same and what differs. The method is that of the paper

> T. Shiota, Y. Enomoto, M. Gorobe, T. Horiyama, T. Kamata, T. Saitoh and R. Uehara, *The Number of Non-overlapping Unfoldings in Convex Polyhedra*, Proceedings of the 37th Canadian Conference on Computational Geometry (CCCG 2025), <https://cccg-wads-2025.eecs.yorku.ca/cccg-papers/4B1.pdf>,

applied to the whole solid: list paths of faces whose two end faces overlap when the path is unfolded, and count, with a ZDD, the spanning trees of the graph of the solid that avoid all of them. The count is 0. The files are in [`vertex60/faces66/`](../vertex60/faces66/).

> [!IMPORTANT]
> **Status: proved, with the help of a computer.** The claim rests on five things (section 4). Each of them has been checked by a person; section 8 says who checked what, and what "checked" means for the two computations. The claim is made for one solid only, at the height factor $2^{-528}$.

## 1. The claim

An *edge unfolding* of a convex polyhedron cuts its surface along edges so that it opens into one flat piece, with every face in one piece. It *overlaps* if two different faces have a common interior point in the plane. A *net* is an edge unfolding that does not overlap.

> **Theorem.** Let $P$ be the convex hull of the 60 points of `vertex60/faces66/solid.json.gz`. Then $P$ is a convex polyhedron with 60 vertices, 124 edges and 66 faces (24 triangles, 34 quadrilaterals and 8 pentagons), and every edge unfolding of $P$ overlaps.

All coordinates are rational. The SHA-256 of the file is `41f3a860ea2010b1f8f28b35ed1c4bc83d4162b5e5a19364211464f790f4b4a5`.

## 2. Where the solid comes from

Nothing in the proof rests on this section. The claim is about the 60 points of the file, whatever their origin.

- **The frame** is that of the 62-vertex and the 70-vertex solids ([`vertex70.md`](vertex70.md)): the same four points $c, r_1, r_2, d$ of a very flat tetrahedron, with a half-turn that maps the solid to itself. Two of the four faces carry a larger cap and two a smaller one, and all cap heights are multiplied by $2^{-528}$.
- **The caps** go back to the two cap templates of Erik D. Demaine that the 70-vertex solid uses, through the changed forms of them that the 62-vertex solid uses. The smaller cap has 7 interior vertices, as in the 62-vertex solid. The larger cap has 21 instead of 22, so the solid has $4 + 2 \cdot 21 + 2 \cdot 7 = 60$ vertices. Of the 22 interior vertices of the larger cap of the 62-vertex solid, 13 form one part: two groups of six vertices and one more. Here they are replaced by 12 vertices, two groups of six, one inside the other. The other nine play the same parts as before, with new coordinates.
- **The faces.** In each larger cap 19 pairs of neighbouring triangles were made coplanar, and in each smaller cap 6, by the choice of the plan and of the heights; the solid is given with its 116 triangles, 50 flat edges and 66 faces (24 in each larger cap, 9 in each smaller one).
- **Who found it.** The solid was found on 2026-12-24 in the private working repository by AI systems working with T. Shiota: **Claude Opus 5.6** and **Claude Fable 5.2** (Anthropic), in two separate sessions, and **GPT-6.3-Astra** (OpenAI), which was asked for ideas and arguments. The arrangement of the 12 vertices, the larger cap with 24 faces and the smaller cap with 9 faces are due to Claude Opus 5.6. Claude Fable 5.2 put the caps together to solids, made the first reductions of the number of faces and ran the checks of that day. GPT-6.3-Astra contributed prescriptions for making edges flat, used on the way from 116 to 66 faces, and an account of how the 12 vertices work.
- **What is not here.** The programs that built the caps and searched for them are not in this repository, and no explanation of why the caps work is claimed. There is no argument through caps for this solid here: the proof of this page is the only argument.
- **How extreme the solid is.** Besides the height factor $2^{-528}$: in each larger cap nine of the 21 interior vertices lie within about $2^{-148}$ of one another, the two closest about $2^{-193}$ apart, in a cap that is more than $2^{8}$ across. The overlaps that the proof uses are as shallow as $2^{-1482}$ (the least orientation of section 6.2).

## 3. The method

Two facts of the paper are used. We state them for $P$.

- **Lemma 1 of the paper.** The edges cut by an edge unfolding of $P$ form a spanning tree of the graph of $P$ (60 vertices, 124 edges).
- **Lemma 3 of the paper.** Let $f_0, f_1, \dots, f_k$ be a path of faces, each sharing an edge with the next, and unfold it by turning each face about the edge it shares with the one before, into the plane of $f_0$. If an edge unfolding of $P$ cuts none of these $k$ shared edges, then it contains this unfolded path as it is. So if $f_0$ and $f_k$ overlap in the unfolded path, the edge unfolding overlaps.

The proof has three steps.

1. $P$ is a convex polyhedron whose faces are exactly the 66 polygons of the file (section 5).
2. A list of 16,724 paths of faces is given. For every path of the list, the interiors of its two end faces have a common point when the path is unfolded (section 6).
3. Every spanning tree of the graph of $P$ leaves all shared edges of at least one listed path uncut (section 7).

By Lemma 1 the cut edges of an edge unfolding form a spanning tree; by step 3 it leaves a listed path uncut; by Lemma 3 and step 2 it overlaps.

The list of paths does not have to be complete, and its paths do not have to be minimal. A missing path could only make the count of step 3 larger than 0. Since the count is 0, nothing is missing that matters.

## 4. What the claim rests on

| | Statement | How it is established | Checked by a person |
|---|---|---|---|
| 1 | $P$ is a convex polyhedron with exactly the 60 vertices, 124 edges and 66 faces of the file | exact rational computation (`convex.py` of the 70-vertex solid, unchanged) and the proof of section 4.2 of [`vertex70-faces88-whole.md`](vertex70-faces88-whole.md) | the proof: T. Kamata, 2026-12-09; the output for this solid: T. Shiota, 2026-12-25 |
| 2 | The edges cut by an edge unfolding of $P$ form a spanning tree of its graph | Lemma 1 of the paper | known; peer-reviewed paper |
| 3 | An unfolding that cuts no shared edge of a path contains the unfolded path | Lemma 3 of the paper | peer-reviewed paper |
| 4 | The end faces of each of the 16,724 listed paths overlap | interval arithmetic with 4096 bits (`certify.py`, section 6) | script read by T. Shiota, 2026-12-09; the one line changed since then accepted by T. Shiota, for the 62-vertex solid on 2026-12-23 and for this one on 2026-12-25; the output seen by T. Shiota, 2026-12-25 |
| 5 | Every spanning tree leaves a listed path uncut | the program of the paper (`count.py`, section 7) | script read by T. Shiota, 2026-12-09; the output seen by T. Shiota, 2026-12-25 |

## 5. The solid is a convex polyhedron

Let $S$ be the set of the 60 points and $H = \operatorname{conv}(S)$. The file also gives 66 polygons, each as a cycle of points.

### 5.1 What is computed

[`vertex70/faces88/whole/convex.py`](../vertex70/faces88/whole/convex.py), the checker written for the 70-vertex solid, is run on this file without any change (exact rational arithmetic; about one second). Its checks, with the numbers for this solid:

1. The 60 points are pairwise distinct.
2. For every polygon: it has at least 3 distinct vertices; they lie on one plane $\pi_i$; every other point of $S$ lies strictly on one side of $\pi_i$. These are 3,712 strict signs.
3. Every polygon is strictly convex in its plane: for each of its sides, all its other vertices lie strictly to the left, seen from outside.
4. Every side belongs to exactly two polygons, which run along it in opposite directions. There are 124 sides.
5. The polygons around every point form one cycle; the dual graph is connected; $60 - 124 + 66 = 2$.
6. Every point is a vertex of some polygon.
7. (Not needed for the proof.) The 116 triangles of the file divide the polygons, each polygon with $m$ vertices into $m - 2$ triangles, and the 50 flat edges of the file are exactly the sides of triangles that are not sides of polygons.

### 5.2 From the checks to the statement

The proof of section 4.2 of [`vertex70-faces88-whole.md`](vertex70-faces88-whole.md) (T. Kamata's note) uses nothing about that solid except checks 2 to 6. It applies word for word, with 60, 124 and 66 in place of 70, 156 and 88: every polygon is a face of $H$, the polygons cover the boundary of $H$, there are no other faces, and the edges of $H$ are exactly the 124 sides. So $P = H$ has the 60 points as its vertices, the 124 sides as its edges and the 66 polygons as its faces, and the graph of $P$ that step 3 uses is the graph of these sides.

### 5.3 The checker rejects wrong data

`convex.py` was run on this solid spoiled on purpose, and it failed every time: a point moved half way to the centroid, a point moved away from the centroid by $2^{-40}$ of its distance, one polygon left out, one polygon reversed, a quadrilateral given as two triangles in its plane, the vertices of a quadrilateral in a crossing order, and the solid given as its 116 triangles.

## 6. The paths and their overlaps

### 6.1 The list

[`vertex60/faces66/whole/paths.jsonl.gz`](../vertex60/faces66/whole/paths.jsonl.gz) has 16,724 lines. A line gives a path of 4 to 20 faces and the edges it crosses. The SHA-256 of the unpacked list is `4402feaf8eac9b4db3b6787c7192677682d6309b32e28b891b14c018a865b217`.

| Faces | Paths | Faces | Paths | Faces | Paths | Faces | Paths |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 56 | 9 | 614 | 14 | 2,378 | 19 | 520 |
| 5 | 116 | 10 | 860 | 15 | 2,280 | 20 | 436 |
| 6 | 170 | 11 | 1,190 | 16 | 1,722 | | |
| 7 | 260 | 12 | 1,600 | 17 | 1,230 | | |
| 8 | 420 | 13 | 2,062 | 18 | 810 | | |

The list was found by the same search as the lists of the 70-vertex and the 62-vertex solids, in the private working repository: a depth-first enumeration, in the manner of rotational unfolding, of the paths of at most 20 faces whose end faces overlap and none of whose proper subpaths has overlapping end faces. It visited 100,401,788 nodes (3.9 core-hours) and used floating-point numbers of 3072 bits, not intervals. That search is not part of the argument and its program is not in this repository: the argument uses only that the listed paths overlap, and that is checked again, path by path, in 6.2. There are overlapping paths with more than 20 faces; they are not needed.

The edges of a line are numbered as in the solid divided into its 116 triangles (174 edges, of which 50 are flat). [`numbering.py`](../vertex70/faces88/whole/numbering.py) of the 70-vertex solid reproduces this numbering; `certify.py` and `count.py` translate it to the 124 edges of $P$ and check that no path crosses a flat edge.

### 6.2 The check with intervals

[`vertex60/faces66/whole/certify.py`](../vertex60/faces66/whole/certify.py) is `certify.py` of the 62-vertex solid with the names of this solid; the computation is the same. It uses [`mope_enum/`](../vertex70/faces88/whole/mope_enum/) of the 70-vertex solid. As there, it treats every path as follows, with interval arithmetic of 4096 bits (`mpmath.iv`).

- It checks that the path is a simple path of the dual graph of $P$ and that consecutive faces share the stated edge.
- It places the faces of the path in the plane of the first face, with intervals for all coordinates, in two different ways (rotations in space about the shared edges; and a frame for every face, joined by rotations in the plane).
- It takes a rational point $w$ of that plane, a triangle of the first face and a triangle of the last face, and checks that the six orientations of $w$ against the sides of the two triangles are intervals above 0. Then $w$ is an interior point of both end faces. A path counts only when this succeeds in both ways of placing the faces.

The point $w$ and the two triangles are chosen by a computation that is not rigorous; only the six interval signs count.

**The line that differs from the 70-vertex solid.** The program first finds a candidate for $w$ with ordinary arithmetic and then rounds it to a rational number. The program of the 62-vertex solid, and so this one, rounds to a grid $2^{512}$ times finer than that of the program of the 70-vertex solid:

```
bits = max(64, 96 - int(mp.floor(mp.log(least, 2)))) + 512
```

The reason is the same as for the 62-vertex solid ([`vertex62-faces78-whole.md`](vertex62-faces78-whole.md), section 6.2). The program measures the plane of the first face in the affine coordinates in which two sides of that face are the unit vectors. In this solid the sides of one face can differ in length by a factor of up to $2^{197}$, and in these coordinates a triangle of an end face can have a side of length $2^{161}$. Against such a side the candidate point is much closer than its orientation suggests, and the point rounded to the coarser grid falls outside. (We looked at 240 of the paths that fail with the coarser grid: each has a side of length about $2^{161}$, and the step of the coarser grid is $2^{59}$ to $2^{64}$ times the distance of the point from the nearest side.)

With the coarser grid, 12,349 of the 16,724 paths are certified and 4,375 are not, and the 12,349 alone do not suffice for step 3: 443,135,463,510,136,613,792 spanning trees avoid all of them (computed in the private working repository with the program of the paper). The finer grid cannot let a wrong point pass: it only decides which rational point is offered to the interval test, and the test is the same.

Result: **16,724 of 16,724 paths are certified, in both ways of placing the faces.** The least lower bound of an orientation is $2^{-1482}$; the greatest width of an interval is $2^{-3763}$. So there are more than 2,200 bits between the two.

As a test of the checker, 12 paths were spoiled by dropping their first or last face; none of the 12 was certified.

## 7. The count

[`vertex60/faces66/whole/count.py`](../vertex60/faces66/whole/count.py) is `count.py` of the 62-vertex solid with the names of this solid. It writes the graph of $P$ (60 vertices, 124 edges) and, for every listed path, the set of edges it crosses, and calls `spanning_tree_zdd` of [CountingNonoverlappingUnfoldings](https://github.com/ShiotaTakumi/CountingNonoverlappingUnfoldings), the program of the paper, unchanged (`make deps` fetches and builds it at a fixed commit).

- Spanning trees: 6,808,620,140,819,462,292,506,104,000. `count.py` also computes this number by the matrix-tree theorem with exact integers, and the two agree.
- After removing the trees that leave one of the 16,724 paths uncut: **0 remain.**

The same count was made in three ways, all with the result 0.

| Program | Graph | Where |
|---|---|---|
| `spanning_tree_zdd`, commit `5cac995` (built 2026-02-21) | $P$, 124 edges | private working repository, 2026-12-24 |
| `spanning_tree_zdd`, commit `d77be67` (the one `make deps` fetches) | $P$, 124 edges | this repository, 2026-12-25 |
| a ZDD loop of the private working repository | the solid divided into 116 triangles, 174 edges, the 50 flat edges never cut | private working repository, 2026-12-24 |

Short paths alone are not enough: when the paths are added in order of length, 1,543,579,795,931,448 trees remain after the first 15,000 of them; none remain after 16,000 (third way).

### Other checks, not part of the proof

Two more things were done in the private working repository. They have not been checked by a person and nothing above rests on them.

- A different list for the same solid, 5,863 paths found by a loop that draws spanning trees not yet excluded, unfolds them and records an overlapping path of each (3,160 trees were drawn), was put through the same interval check (2,232 of them needed the finer grid of 6.2) and the same count: all paths certified, 0 trees remain.
- A second implementation of steps 1 to 3, written by Claude Opus 5.6, uses none of the programs above (its own exact check of the solid, its own way of placing the faces with integer intervals, its own ZDD). On that second list it also finds that every path overlaps and that 0 trees remain.

## 8. Who checked what

AI systems took part in this work: Claude Opus 5.6 and Claude Fable 5.2 (Anthropic) and GPT-6.3-Astra (OpenAI). This section says where, and what people did.

- **The solid** was found by these systems (section 2). The proof does not depend on how it was found.
- **Statement 1 (convexity).** `convex.py` and the proof were written for the 70-vertex solid by an AI assistant working with T. Kamata, who confirmed the proof on 2026-12-09. The proof uses only the checks of `convex.py`, so it holds for any data that pass them. For this solid the checker was run on T. Shiota's machine by Claude, which reported the output to him (`convex polyhedron: OK`); T. Shiota saw it on 2026-12-25.
- **Statements 2 and 3 (the lemmas).** They are Lemmas 1 and 3 of the paper cited above, which is peer-reviewed; both authors of this repository are among its authors.
- **Statements 4 and 5 (the computations).** The programs that decide are not new: `mope_enum` is code of T. Shiota's repository UnunfoldablePolyhedra, and `spanning_tree_zdd` is the program of the paper. The two scripts that hand the solid and the list to these programs are those of the 70-vertex solid, which T. Shiota read on 2026-12-09. For this solid they differ in the names of the solid and in the one line of 6.2. T. Shiota accepted that line on 2026-12-23 for the 62-vertex solid, as a change that only makes the grid of the candidate point finer, and on 2026-12-25 for this solid. Claude ran the commands on T. Shiota's machine and reported the outputs to him (16,724 of 16,724 paths certified; 0 trees remain); T. Shiota saw them on 2026-12-25. The method is that of his paper and of his doctoral thesis.
- **The list of paths** was produced by the search program of the private working repository, the one that produced the lists of the 70-vertex and the 62-vertex solids. Nothing rests on it (6.1).

## 9. What is trusted

- Lemmas 1 and 3 of the paper.
- The code of `mope_enum/` (placing the faces, dividing them into triangles) and the interval arithmetic of mpmath. The two ways of placing the faces share the interval arithmetic and the triangulation, not the placement.
- `spanning_tree_zdd` and TdZdd. The number of spanning trees is confirmed by the matrix-tree theorem; the removal of trees is not confirmed, within the proof, by a second program of other authors.
- That `certify.py` and `count.py` hand over the data correctly. Two mistakes they could make are excluded by checks inside them: `certify.py` checks that every path is a path of the dual graph of $P$ across the stated edges, and `count.py` checks that the edges it writes are exactly the sides of the 66 polygons.
- Python's integers and fractions.

## 10. What is not claimed

- Nothing is claimed for other height factors. The solid is one fixed set of rational points.
- We do not claim that 60 is the least number of vertices, or 66 the least number of faces, of a convex polyhedron with no net.
- The solid is extremely flat and has features on very different scales (section 2). It cannot be drawn to scale or built.
- The cap templates to which the caps of this solid go back are due to Erik D. Demaine ([`vertex70.md`](vertex70.md), section 1). Nothing is claimed here about the solids and the proofs of his repository.
- No explanation of why this solid has no net is claimed. In particular nothing is claimed about caps with 21 or 7 interior vertices in general.
- Items 1 to 10 of this repository remain proof drafts. This page does not make their lemmas checked.
- The method does not scale without change: the list was cut off at 20 faces, and it happened to suffice for this solid.

## 11. Running the check

Needed: Python 3.11 or newer with [mpmath](https://pypi.org/project/mpmath/) (tested with Python 3.12.0 and mpmath 1.3.0), and for the count the program built by `make deps`.

```bash
make vertex60-faces66-convex
```

```bash
make vertex60-faces66-whole-certify
```

```bash
make vertex60-faces66-whole-count
```

`make vertex60-faces66-whole` runs the three. With [uv](https://docs.astral.sh/uv/), add `PYWHOLE="uv run --python 3.12 --with mpmath python"`.

| Command | Checks | Time here |
|---|---|---|
| `make vertex60-faces66-convex` | statement 1 (section 5.1) | 1 s |
| `make vertex60-faces66-whole-certify` | statement 4: writes `certify.json`, and the record of every path (triangles, the point $w$, margins) to `build/vertex60-faces66-whole/certify.jsonl.gz` | 3 min on 28 cores |
| `make vertex60-faces66-whole-count` | statement 5: writes `count.json` | 3 min |

"Here" is a Mac with 28 cores (Apple M3 Ultra), which was also doing other work. Both commands end with an error if a path is not certified or if a tree remains. The two summaries were written by these commands on 2026-12-25 and are kept in the repository.
