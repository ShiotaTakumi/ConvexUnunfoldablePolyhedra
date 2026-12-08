# Convex Ununfoldable Polyhedra

Dürer's conjecture says that every convex polyhedron has an edge unfolding without overlap (a net). On 2026-11-27 Robert D. Barish published a claimed counterexample, with a formalization in Lean 4: <https://github.com/RBarish-UTokyo/Durer-Counterexample-Lean4>. On 2026-12-08 Erik D. Demaine published much smaller ones, down to a convex polyhedron with 87 vertices and 170 faces, also with a formalization in Lean 4: <https://github.com/edemaine/ununfoldable-convex>. The smallest solid of this repository, with 70 vertices, is built from the two cap templates of that 87-vertex solid (items 9 and 10 below).

> **Status: a proof draft, not a proof.** Everything that a computer checks here passes. The lemmas that connect those checks to the claims **have not yet been checked by a person** (they were written with an AI assistant, Claude). Until they are checked, nothing here should be cited as proved.

This repository, by Takumi Shiota (University of Hyogo) and Tonan Kamata (Japan Advanced Institute of Science and Technology), contains ten things.

1. **A check of Barish's solid that does not use Lean.** The solid has 276 vertices and 548 faces. With ZDD counting and exact rational and interval arithmetic we obtain a proof draft that the solid, squeezed vertically by any factor 0 < s ≤ 2^-128, has no net. The computer part passes. Barish states his claim for 0 < s ≤ 2^-32768, which lies inside this range.
2. **A smaller candidate.** A solid with 168 vertices and 332 faces: a tetrahedron with a cap of 41 interior vertices on each face, where Barish's cap has 68. Its coordinates are ours. The same computer checks pass for 0 < s ≤ 2^-128.
3. **A 141-vertex solid of another kind.** A closed convex polyhedron with rational coordinates, 141 vertices and 269 faces (260 triangles and 9 quadrilaterals), built on a frame of five vertices whose surface is divided into five caps of two kinds; one of the caps contains the quadrilateral face X D U r₀. Its height factor is fixed at 2^-528; the claim is made for this one solid only. The computer checks that every edge unfolding of it overlaps pass ([docs/vertex141.md](docs/vertex141.md)).
4. **A 132-vertex solid of the same kind.** A closed convex polyhedron with rational coordinates, 132 vertices and 256 faces (252 triangles and 4 quadrilaterals): a tetrahedron with four caps, three made from the larger cap template of the 141-vertex solid and one from the smaller. Its height factor is fixed at 2^-528; the claim is made for this one solid only. The computer checks that every edge unfolding of it overlaps pass ([docs/vertex132.md](docs/vertex132.md)).
5. **A 118-vertex solid of the same kind.** A closed convex polyhedron with rational coordinates, 118 vertices and 214 faces (196 triangles and 18 quadrilaterals), built on a frame of six vertices whose surface is divided into six caps: two made from the larger cap template, each containing a quadrilateral face, and four from the smaller one. Its height factor is fixed at 2^-528; the claim is made for this one solid only. The computer checks that every edge unfolding of it overlaps pass ([docs/vertex118.md](docs/vertex118.md)).
6. **A 101-vertex solid of the same kind.** A closed convex polyhedron with rational coordinates, 101 vertices and 190 faces (182 triangles and 8 quadrilaterals): a tetrahedron with four caps, two made from the larger cap template and two smaller caps, each containing four quadrilateral faces: one smaller cap has the faces of the smaller template of the earlier solids with new coordinates, and the other has one more interior vertex and different faces. Its height factor is fixed at 2^-528; the claim is made for this one solid only. The computer checks that every edge unfolding of it overlaps pass ([docs/vertex101.md](docs/vertex101.md)).
7. **A 100-vertex solid of the same kind.** A closed convex polyhedron with rational coordinates, 100 vertices and 196 faces, all triangles: a tetrahedron with four caps, two made from the larger cap template and two from one new smaller template with 8 interior vertices. Unlike in the 101-vertex solid, the two smaller caps share the shortest edge of the tetrahedron, and a half-turn maps the solid to itself. Its height factor is fixed at 2^-528; the claim is made for this one solid only. The computer checks that every edge unfolding of it overlaps pass ([docs/vertex100.md](docs/vertex100.md)).
8. **The 100-vertex solid with 120 faces.** The 100-vertex solid with the heights of 76 of its vertices changed by very small amounts, so that 76 pairs of neighbouring triangles become coplanar: a closed convex polyhedron with rational coordinates, 100 vertices and 120 faces (58 triangles, 50 quadrilaterals, 10 pentagons and 2 hexagons). The checks of the 100-vertex solid are repeated for it, with a new list of clauses for the larger caps, on the solid divided into the 196 triangles; an edge unfolding of the solid with 120 faces is an unfolding of the divided solid that cuts none of the 76 flat edges. The claim is made for this one solid only, and 120 is not claimed to be least. The computer checks pass ([docs/vertex100-faces120.md](docs/vertex100-faces120.md)).
9. **A 70-vertex solid built from Erik D. Demaine's caps.** A closed convex polyhedron with rational coordinates, 70 vertices and 136 faces, all triangles: a tetrahedron with four caps arranged as in the 100-vertex solid, two made from a cap template with 25 interior vertices and two from a template with 8. **Both templates are due to Erik D. Demaine**, who published them, together with an 87-vertex solid that has three caps of the larger kind and one of the smaller, in <https://github.com/edemaine/ununfoldable-convex> (commit `a5c5464`, read on 2026-12-08). What is done here is to put two caps of each kind on a tetrahedron, with one corner of the larger template moved and the far corner of the smaller one placed anew, and to check the result with the programs of this repository; his programs and proofs were not run or checked by us. Its height factor is fixed at 2^-528, so it is far flatter than his solids; the claim is made for this one solid only. The computer checks that every edge unfolding of it overlaps pass ([docs/vertex70.md](docs/vertex70.md)).
10. **The 70-vertex solid with 88 faces.** The 70-vertex solid with the heights of 48 of its vertices changed, so that 48 pairs of neighbouring triangles become coplanar: a closed convex polyhedron with rational coordinates, 70 vertices and 88 faces (48 triangles, 32 quadrilaterals and 8 pentagons). The method and the checks are those of the 100-vertex solid with 120 faces, with a new list of clauses for the larger caps. The claim is made for this one solid only, and 88 is not claimed to be least. The computer checks pass ([docs/vertex70-faces88.md](docs/vertex70-faces88.md)).

## How independent this is

- From Barish's repository we used only the coordinate tables: `incoming/barish-02aa6aa/FlatDurer/Coordinates.lean` (Apache License 2.0), read as data.
- We read the overview in his README. We did not read his Lean proofs, and we did not run them. Lean is not used anywhere in this repository.
- The 168-vertex candidate is not his template with vertices removed. It is built from formulas ([docs/coordinates.md](docs/coordinates.md), section 9; `python/durer/unit.py`).
- The 141-, 132-, 118-, 101- and 100-vertex solids use none of his coordinates. They are built by `vertex141/construct.py`, `vertex132/construct.py`, `vertex118/construct.py`, `vertex101/construct.py` and `vertex100/construct.py` from the data in their directories. The solid with 120 faces is built by `vertex100/faces120/flatten.py` from the 100-vertex solid.
- The 70-vertex solid is not independent of Demaine's work: its two cap templates are his. From his repository we used three coordinate tables, copied by hand as data (`incoming/demaine-a5c5464/`; that repository had no licence file when we read it, see [NOTICE](NOTICE)). We read its README and its `docs/PROGRESSION.md`. We did not run its programs and did not read its Lean files. The frame, the placement of the caps, the clauses and all checks of the 70-vertex solid are ours (`vertex70/`); the solid with 88 faces is built from it by `vertex70/faces88/flatten.py`.

## The argument

The first two solids are a tetrahedron with the same *cap* glued onto each of its four faces (four *cells*). The solid is squeezed vertically by a factor s.

1. In any edge unfolding of the solid, at least one of the four cells unfolds in one piece, and the edges cut inside it form a *rim-rooted forest* of the cap (exact, integers).
2. Every rim-rooted forest of the cap satisfies at least one *clause* of a finite list (exact, counted with ZDDs; nothing is left).
3. For every clause, two fixed faces overlap in the unfolding along any forest that satisfies it, for every 0 < s ≤ 2^-128. This follows from four inequalities per clause, checked with rationals and intervals on each of the four cells.

Steps 1 to 3 rest on lemmas 0 to 7 and theorems A and B of [docs/proof.md](docs/proof.md). The lemmas are the part that a person has not yet checked.

The 141-vertex solid is not a tetrahedron with four equal caps, and its argument is different: in any edge unfolding, counting the 8 edges along which its caps meet shows that one of its five caps unfolds in one piece under a condition that forces an overlap. Its three larger caps use the same kind of clauses (paths and leaves) and a cover of their rim-rooted forests; see [docs/vertex141.md](docs/vertex141.md). The 132-vertex solid is built from the same two cap templates on a tetrahedron, and its argument counts the 6 edges of the tetrahedron, along which its four caps meet; the checks of the caps are the same ([docs/vertex132.md](docs/vertex132.md)). The 118-vertex solid has two caps from the larger template and four from the smaller; its argument counts the 10 edges along which its six caps meet ([docs/vertex118.md](docs/vertex118.md)). The 101-vertex solid is again a tetrahedron, with two caps from the larger template and two smaller caps; its argument counts the 6 edges of the tetrahedron and needs the edges of the two smaller caps across which they meet the larger caps to be distinct ([docs/vertex101.md](docs/vertex101.md)). The 100-vertex solid uses the argument of the 101-vertex solid with the caps arranged differently on the tetrahedron; its larger caps have a new list of clauses, whose cover is counted with a ZDD as for the first two solids ([docs/vertex100.md](docs/vertex100.md)). The solid with 120 faces uses the argument of the 100-vertex solid on the solid divided into triangles, some of which are coplanar ([docs/vertex100-faces120.md](docs/vertex100-faces120.md)). The 70-vertex solid has the combinatorial arrangement of the 100-vertex solid (two larger caps sharing one edge of the tetrahedron, two smaller caps sharing the opposite edge) and uses its argument, with clauses of its own for both kinds of caps ([docs/vertex70.md](docs/vertex70.md)); its version with 88 faces relates to it as the solid with 120 faces relates to the 100-vertex solid ([docs/vertex70-faces88.md](docs/vertex70-faces88.md)).

| | Barish's solid | 168-vertex candidate | 141-vertex solid | 132-vertex solid | 118-vertex solid | 101-vertex solid | 100-vertex solid | 100-vertex solid with 120 faces | 70-vertex solid | 70-vertex solid with 88 faces |
|---|---|---|---|---|---|---|---|---|---|---|
| Vertices, faces | 276, 548 | 168, 332 | 141, 269 | 132, 256 | 118, 214 | 101, 190 | 100, 196 | 100, 120 | 70, 136 | 70, 88 |
| Interior vertices of the cap | 68 | 41 | 40 (three caps), 8 (two caps) | 40 (three caps), 8 (one cap) | 40 (two caps), 8 (four caps) | 40 (two caps), 8 and 9 (one cap each) | 40 (two caps), 8 (two caps) | the same as for the 100-vertex solid | 25 (two caps), 8 (two caps); both templates by E. D. Demaine | the same as for the 70-vertex solid |
| Rim-rooted forests of the cap | 450781154655071015184042386828186604506624 (about 4.5 × 10^41) | 10460311329042987930029824 (about 1.0 × 10^25) | 2247851612225363333449728 (about 2.2 × 10^24), for the caps with 40 | the same as for the 141-vertex solid | the same as for the 141-vertex solid | the same as for the 141-vertex solid | the same as for the 141-vertex solid | the same as for the 141-vertex solid | 1685848191816256 (about 1.7 × 10^15), for the caps with 25 | the same as for the 70-vertex solid |
| Clauses (seeds + leaves) | 902 + 27,585 | 546 + 353 | 349 paths + 200 leaves; 186 paths for each cap with 8 | 349 paths + 200 leaves; 186 paths for the cap with 8 | 349 paths + 200 leaves; 186 paths for each cap with 8 | 349 paths + 200 leaves; 75 paths for the cap with 8, 180 for the cap with 9 | 247 paths + 338 leaves; 143 paths for each cap with 8 | 239 paths + 344 leaves; 143 paths for each cap with 8 | 125 paths + 319 leaves; 151 paths for each cap with 8 | 118 paths + 359 leaves; 151 paths for each cap with 8 |
| Inequalities (C1) to (C4), all four cells | pass for all 0 < s ≤ 2^-128 | pass for all 0 < s ≤ 2^-128 | overlaps checked on the actual coordinates, height factor 2^-528 only | overlaps checked on the actual coordinates, height factor 2^-528 only | overlaps checked on the actual coordinates, height factor 2^-528 only | overlaps checked on the actual coordinates, height factor 2^-528 only | overlaps checked on the actual coordinates, height factor 2^-528 only | overlaps checked on the actual coordinates of the solid divided into 196 triangles, height factor 2^-528 only | overlaps checked on the actual coordinates, height factor 2^-528 only | overlaps checked on the actual coordinates of the solid divided into 136 triangles, height factor 2^-528 only |
| Forests left by the cover | 0 | 0 | 0 (and 0 of the 10,264 spanning trees for each cap with 8) | 0 (and 0 of the 10,264 spanning trees for the cap with 8) | 0 (and 0 of the 10,264 spanning trees for each cap with 8) | 0 (and 0 of the 10,264 spanning trees for the cap with 8, 0 of the 52,811 for the cap with 9) | 0 (and 0 of the 46,823 spanning trees for each cap with 8) | 0 (and 0 of the 46,823 spanning trees for each cap with 8) | 0 (and 0 of the 63,800 spanning trees for each cap with 8) | 0 (and 0 of the 63,800 spanning trees for each cap with 8) |
| Written up in | [docs/proof.md](docs/proof.md) | [docs/small.md](docs/small.md), section 8 | [docs/vertex141.md](docs/vertex141.md) | [docs/vertex132.md](docs/vertex132.md) | [docs/vertex118.md](docs/vertex118.md) | [docs/vertex101.md](docs/vertex101.md) | [docs/vertex100.md](docs/vertex100.md) | [docs/vertex100-faces120.md](docs/vertex100-faces120.md) | [docs/vertex70.md](docs/vertex70.md) | [docs/vertex70-faces88.md](docs/vertex70-faces88.md) |
| Results | `output/proof/` | `output/small/unit/` | `vertex141/` (printed by `make vertex141`) | `vertex132/` (printed by `make vertex132`) | `vertex118/` (printed by `make vertex118`) | `vertex101/` (printed by `make vertex101`) | `vertex100/` (printed by `make vertex100`) | `vertex100/faces120/` (printed by `make vertex100-faces120`) | `vertex70/` (printed by `make vertex70`) | `vertex70/faces88/` (printed by `make vertex70-faces88`) |

## What is not done

- The lemmas ([docs/proof.md](docs/proof.md), sections 2 to 8) have not been checked by a person. An AI agent that had not seen them before reviewed them once; that does not replace a person.
- The code of the checker (`python/durer/certify.py`) and of the ZDD filter (`cpp/survivor_loop/src/branch_filter.hpp`) has not been read by a person.
- We have not compared our argument with Barish's proof.
- The lemmas of [docs/vertex141.md](docs/vertex141.md), [docs/vertex132.md](docs/vertex132.md), [docs/vertex118.md](docs/vertex118.md), [docs/vertex101.md](docs/vertex101.md) and [docs/vertex100.md](docs/vertex100.md) (the reduction to the two local lemmas, and the overlap lemmas it uses) have not been checked by a person, and the code in `vertex141/`, `vertex132/`, `vertex118/`, `vertex101/` and `vertex100/` has not been read by a person. For the 141-, 132-, 118-, 101- and 100-vertex solids only the height factor 2^-528 is checked.
- For the solid with 120 faces, in addition: the reading of the argument of the 100-vertex solid for a solid in which some neighbouring triangles are coplanar ([docs/vertex100-faces120.md](docs/vertex100-faces120.md), section 3) has not been checked by a person, and the code in `vertex100/faces120/` has not been read by a person. We do not know the least number of faces of a convex polyhedron with no net.
- For the 70-vertex solid: that the argument of the 100-vertex solid can be read for it ([docs/vertex70.md](docs/vertex70.md), section 3) has not been checked by a person, and the code in `vertex70/` has not been read by a person; only the height factor 2^-528 is checked. Nothing is claimed here about the solids and the proofs of Demaine's repository, which we did not check. For its version with 88 faces the remarks on the solid with 120 faces apply as well ([docs/vertex70-faces88.md](docs/vertex70-faces88.md), section 7).
- We do not know whether a convex polyhedron with fewer than 70 vertices and no net exists. With the two templates of the 70-vertex solid and the arrangements of caps that we know how to use, 70 is the least number. For the 168-vertex candidate we computed: if any one of the 41 interior vertices of its cap is removed, a rim-rooted forest without overlap appears in the first-order model (`make unit-removal`). That says this cap cannot lose a vertex; it says nothing about other designs.

## Looking at the candidate

- `output/small/unit/stl/solid.html`: a page to turn the solid around (one file, no library; open it in a browser). It also has a plan of the real cap that can be magnified exactly, because the page keeps the coordinates as integers.
- `output/small/unit/stl/solid.stl`: the real coordinates rounded to floating point. The details of the solid are far too small for that (the two nearest vertices are 2^-73.2 apart), so a viewer shows a tetrahedron.
- `output/small/unit/stl/solid_schematic.stl`: a drawing with the same faces, redrawn so that they can be seen. It is not the candidate itself.
- `vertex141/viewer.html`: a page to turn the 141-vertex solid around (one file, works offline). It shows a schematic that keeps how the faces connect, and the solid in true proportions.
- `vertex101/viewer.html`: the same kind of page for the 101-vertex solid.

## Running the checks

Needed: Python 3 (standard library only; tested with 3.12), a C++17 compiler, MPFR and GMP, CMake, git, make. On macOS: `brew install mpfr cmake`. For `make vertex141`, `make vertex132`, `make vertex118` and `make vertex101` only: Python 3.11 or newer with [python-flint](https://pypi.org/project/python-flint/), and [drat-trim](https://github.com/marijnheule/drat-trim) on the command path; for `make vertex141-design`, `make vertex132-design` and `make vertex118-design` also [mpmath](https://pypi.org/project/mpmath/). With [uv](https://docs.astral.sh/uv/), `make vertex141 PY141="uv run --python 3.12 --with python-flint --with mpmath python"` fetches the two Python packages (and likewise with `PY132` for `make vertex132`, `PY118` for `make vertex118` and `PY101` for `make vertex101`). `make vertex100`, `make vertex100-faces120`, `make vertex70` and `make vertex70-faces88` need Python 3.11 or newer with python-flint and the tools built by `make build`; they do not need drat-trim (`PY100` sets their Python).

```bash
make deps
```

```bash
make build
```

```bash
make check
```

| Command | What it does | Time here |
|---|---|---|
| `make deps` | Fetches CountingNonoverlappingUnfoldings (with TdZdd) at a fixed commit into `third_party/` and builds its ZDD tool | not timed |
| `make build` | Builds the C++ tools of this repository | not timed |
| `make check` | Exact checks of the template and of Barish's solid: the data, strict convexity, how the cells meet, the count of forests | 2 s |
| `make check-fo` | The first-order model against exhaustive results on small caps | 3 s |
| `make proof` | Barish's solid: the inequalities of all clauses on the four cells for 0 < s ≤ 2^-128, and the cover | 14 min |
| `make unit` | The 168-vertex candidate: builds the cap, finds clauses, checks the inequalities on the four cells for 0 < s ≤ 2^-128, checks the solid exactly, runs the cover; writes the STL files and the viewer page | 2 min |
| `make unit-removal` | The cap without one interior vertex: each recorded forest is checked again exactly | 3 min |
| `make proof-selftest` | Checks that are not part of the argument: exhaustive tests on small caps, the certificates against real unfoldings, the displacement identity, the cover on sampled forests | 2 min |
| `make vertex141` | The 141-vertex solid: rebuilds the coordinates and compares them with the stored ones, checks convexity exactly, checks the overlaps of all clauses and paths on the actual coordinates, and checks both covers | 15 s |
| `make vertex141-design` | The 141-vertex solid: recomputes the frame and the stretch factors from the shape of the caps and compares it with the stored rationals (not part of the argument) | 1 s |
| `make vertex132` | The 132-vertex solid: the same checks as `make vertex141` | 15 s |
| `make vertex132-design` | The 132-vertex solid: recomputes the frame and the stretch factor from the shape of the caps and compares it with the stored rationals (not part of the argument) | 1 s |
| `make vertex118` | The 118-vertex solid: the same checks as `make vertex141` | 25 s |
| `make vertex118-design` | The 118-vertex solid: recomputes the six frame points and the six height columns from the shape of the caps and compares them with the stored rationals (not part of the argument) | 1 s |
| `make vertex101` | The 101-vertex solid: the same checks as `make vertex141`, on two caps of each kind | 20 s |
| `make vertex100` | The 100-vertex solid: rebuilds the coordinates and compares them with the stored ones, checks convexity exactly, checks the overlaps of all clauses and paths on the actual coordinates, counts the cover of the larger caps with the ZDD tool, and checks the smaller caps a second time with other code | 20 s |
| `make vertex100-design` | The 100-vertex solid: rebuilds its smaller cap template exactly from that of the 132- and 118-vertex solids, and prints the angles of the frame (not part of the argument) | 1 s |
| `make vertex100-faces120` | The 100-vertex solid with 120 faces: rebuilds the coordinates from the 100-vertex solid and compares them with the stored ones, checks exactly that the 120 polygons are the faces of the convex hull and are the 196 triangles glued along 76 flat edges, and repeats the checks of `make vertex100` on the solid divided into triangles, with its own clauses for the larger caps | 30 s |
| `make vertex100-faces120-search` | The 100-vertex solid with 120 faces: the greedy search for the flat edges, which writes the files of `vertex100/faces120/` again (not part of the argument) | 15 min |
| `make vertex70` | The 70-vertex solid: the same checks as `make vertex100`, with its own clauses | 15 s |
| `make vertex70-design` | The 70-vertex solid: compares the SHA-256 of the tables copied from Demaine's repository, rebuilds the larger cap and the recipe of the solid exactly from them, and prints the angles of the frame (not part of the argument) | 1 s |
| `make vertex70-faces88` | The 70-vertex solid with 88 faces: the same checks as `make vertex100-faces120`, on the solid divided into its 136 triangles | 20 s |
| `make vertex70-faces88-search` | The 70-vertex solid with 88 faces: the greedy search for the flat edges, which writes the files of `vertex70/faces88/` again (not part of the argument) | 8 min |
| `make small`, `make simple` | A second, smaller list of clauses for Barish's solid, and three caps with readable coordinates | 2 min, 7 min |

### What was run here

On 2026-11-29 every target of the table was run inside this repository alone (macOS 26.5 on arm64, Apple clang 17, Python 3.12, CMake 4.2; the ZDD code fetched by `make deps`). All of them finished without error:

- `make check`: 40 PASS, 0 FAIL. `make check-fo`: 3 PASS.
- `make proof`: on each of the four cells, leaves 27,585 / 27,585 and seeds 902 / 902; the cover leaves 0 forests. The four certificates and `output/proof/cover.json` came out identical, byte for byte, to the ones made in the private working repository.
- `make unit`: 0 forests left in the first-order model, leaves 353 / 353 and seeds 546 / 546 on each of the four cells, the cover leaves 0 forests. The cap, the clause lists, the summary and the cover result came out identical, byte for byte.
- On 2026-12-02, `make vertex141` and `make vertex141-design` (Python 3.12 with python-flint and mpmath through uv, drat-trim from Homebrew): the coordinates rebuilt equal the stored ones; 37,113 strict sign checks of convexity; in each of the three caps with 40 interior vertices, 349 paths and 200 leaf clauses verified; in each of the two caps with 8, 0 of the 10,264 spanning trees left; the cover of the rim-rooted forests verified by drat-trim; the frame and the stretch factors match the stored rationals.
- On 2026-12-02, `make vertex132` and `make vertex132-design` in the same way: the coordinates rebuilt equal the stored ones; 33,020 strict sign checks of convexity; in each of the three caps with 40 interior vertices, 349 paths and 200 leaf clauses verified; in the cap with 8, 0 of the 10,264 spanning trees left; the cover verified by drat-trim; the frame and the stretch factor match the stored rationals. `make check` again: 40 PASS, 0 FAIL.
- On 2026-12-02, `make vertex118` and `make vertex118-design` in the same way: the coordinates rebuilt equal the stored ones; 24,592 strict sign checks of convexity; in each of the two caps with 40 interior vertices, 349 paths and 200 leaf clauses verified; in each of the four caps with 8, 0 of the 10,264 spanning trees left; the cover verified by drat-trim; the six frame points and the six height vectors match the stored rationals. `make check` again: 40 PASS, 0 FAIL.
- On 2026-12-03, `make vertex101` in the same way, also in a fresh copy of the repository: the coordinates rebuilt equal the stored ones; 18,612 strict sign checks of convexity; in each of the two caps with 40 interior vertices, 349 paths and 200 leaf clauses verified; in the cap with 8, 0 of the 10,264 spanning trees left, and in the cap with 9, 0 of the 52,811; the cover verified by drat-trim. `make check` again: 40 PASS, 0 FAIL; `make vertex118` again: no error.
- On 2026-12-06, `make vertex100` and `make vertex100-design` (Python 3.12 with python-flint 0.9.0, the tools built by `make build`), also in a fresh copy of the files of the repository with the ZDD code of `make deps` already fetched: the coordinates rebuilt equal the stored ones; 19,012 strict sign checks of convexity; the ZDD of the rim-rooted forests has 2,247,851,612,225,363,333,449,728 of them, and the 247 paths and 338 leaf clauses leave 0; in each of the two caps with 40 interior vertices, 247 paths and 338 leaf clauses verified; in each of the two caps with 8, 0 of the 46,823 spanning trees left, and the same result in the second check with other code; the smaller template is rebuilt exactly from that of the 132- and 118-vertex solids. `make check` again: 40 PASS, 0 FAIL. `make vertex141`, `make vertex132`, `make vertex118` and `make vertex101` were not run again for this version (their files are unchanged; drat-trim was not installed on the machine used).
- On 2026-12-08, `make vertex100-faces120` (Python 3.12 with python-flint 0.9.0, the tools built by `make build`), also in a fresh copy of the files of the repository with the ZDD code of `make deps` already fetched: the coordinates rebuilt from the 100-vertex solid equal the stored ones; the 120 polygons are the faces of the convex hull (11,564 strict sign checks) and are the 196 triangles glued along 76 flat edges; the 239 paths and 344 leaf clauses leave 0 of the 2,247,851,612,225,363,333,449,728 rim-rooted forests and are verified in each of the two caps with 40 interior vertices; in each of the two caps with 8, 0 of the 46,823 spanning trees left, and the same result in the second check. `make vertex100-faces120-search` (6 processes, 14 minutes) wrote the four data files of `vertex100/faces120/` again with the same bytes. `make check` again: 40 PASS, 0 FAIL; `make vertex100` again: no error. `make vertex141`, `make vertex132`, `make vertex118` and `make vertex101` were not run again for this version.
- On 2026-12-08, `make vertex70`, `make vertex70-design` and `make vertex70-faces88` (Python 3.12 with python-flint 0.9.0, the tools built by `make build`), also in a fresh copy of the files of the repository with the ZDD code of `make deps` already fetched. The 70-vertex solid: the coordinates rebuilt equal the stored ones; 9,112 strict sign checks of convexity; the ZDD of the rim-rooted forests has 1,685,848,191,816,256 of them, and the 125 paths and 319 leaf clauses leave 0; in each of the two caps with 25 interior vertices, 125 paths and 319 leaf clauses verified; in each of the two caps with 8, 0 of the 63,800 spanning trees left, and the same result in the second check with other code; the three tables copied from Demaine's repository have the recorded SHA-256, and the larger cap and the recipe are rebuilt exactly from them. The solid with 88 faces: the coordinates rebuilt from the 70-vertex solid equal the stored ones; the 88 polygons are the faces of the convex hull (5,848 strict sign checks) and are the 136 triangles glued along 48 flat edges; the 118 paths and 359 leaf clauses leave 0 of the rim-rooted forests and are verified in each of the two caps with 25 interior vertices; in each of the two caps with 8, 0 of the 63,800 spanning trees left, and the same result in the second check. `make vertex70-faces88-search` (one process, 8 minutes) wrote the four data files of `vertex70/faces88/` again with the same bytes. `make check` again: 40 PASS, 0 FAIL; `make vertex100` and `make vertex100-faces120` again: no error. `make vertex141`, `make vertex132`, `make vertex118` and `make vertex101` were not run again for this version. The programs of Demaine's repository were not run.
- `make unit-removal`: 45 PASS, 0 FAIL. `make proof-selftest`, `make small`, `make simple`: no error.

Not run here:

- The searches that produced the clause lists of Barish's solid (`output/proof/seeds.jsonl`, `output/proof/leaves.jsonl`; see [docs/search.md](docs/search.md)). The lists are taken as given; `make proof` checks them.
- The screening of the variants of the template ([docs/variants.md](docs/variants.md)) and the runs at fixed s of [docs/solid.md](docs/solid.md), section 5. Their summaries under `output/` are the ones made in the private working repository.
- `tools/small/mma_colors.wls` (it needs Wolfram Engine). The table `python/durer/mma_colors.txt` was made earlier with Mathematica.
- A build on Linux, or with another compiler.

## Layout

| Path | Contents |
|---|---|
| `docs/proof.md` | The proof draft for Barish's solid: the claim, the lemmas, the inequalities of the certificates, what the computer checks, what is trusted |
| `docs/small.md` | The first-order model, the structure of the template, the rules by which forests die, and the cap with 41 interior vertices |
| `docs/coordinates.md` | Caps written by formulas; the formulas of the 41-vertex cap |
| `docs/template.md`, `docs/solid.md` | The template and the solid: data, edge numbering, exact checks, the four cells |
| `docs/search.md`, `docs/mechanism.md`, `docs/variants.md` | How the clauses were found; why the overlaps occur; the template with vertices removed (numerical) |
| `incoming/` | The coordinate file of Barish's repository, unchanged, with its licence; coordinate tables copied by hand from Demaine's repository |
| `python/durer/` | Reading the data, the exact checks, the checker of the certificates (`certify.py`), the cover (`cover.py`), the caps (`unit.py`, `gadget.py`), the solid of a cap (`solid_of.py`), the STL files and the viewer |
| `cpp/` | The search for overlapping paths (`mope_search`), the ZDD loop and the clause filter (`survivor_loop`), the first-order tools (`fo_search`) |
| `data/` | The template and the four cells in the form the tools read (generated; `make data`) |
| `output/` | Results: clause lists, certificates, covers, summaries |
| `docs/vertex141.md` | The 141-vertex solid: construction, the two local lemmas, the global argument, what the computer checks |
| `vertex141/` | The 141-vertex solid: its data, the scripts that build and check it, and the viewer page |
| `docs/vertex132.md` | The 132-vertex solid: construction, the counting argument on the tetrahedron, what the computer checks |
| `vertex132/` | The 132-vertex solid: its data and the scripts that build and check it |
| `docs/vertex118.md` | The 118-vertex solid: construction, the counting argument on six caps, what the computer checks |
| `vertex118/` | The 118-vertex solid: its data and the scripts that build and check it |
| `docs/vertex101.md` | The 101-vertex solid: construction, the counting argument on the tetrahedron, what the computer checks |
| `vertex101/` | The 101-vertex solid: its data, the scripts that build and check it, and the viewer page |
| `docs/vertex100.md` | The 100-vertex solid: construction, the counting argument on the tetrahedron, what the computer checks |
| `vertex100/` | The 100-vertex solid: its data and the scripts that build and check it |
| `docs/vertex100-faces120.md` | The 100-vertex solid with 120 faces: how the edges are made flat, why the checks on the triangles suffice, what the computer checks |
| `vertex100/faces120/` | The 100-vertex solid with 120 faces: its data and the scripts that build, check and search it |
| `docs/vertex70.md` | The 70-vertex solid: what comes from Demaine's repository, construction, how the argument of the 100-vertex solid is read for it, what the computer checks |
| `vertex70/` | The 70-vertex solid: its data and the scripts that build and check it |
| `docs/vertex70-faces88.md` | The 70-vertex solid with 88 faces: how the edges are made flat, what the computer checks |
| `vertex70/faces88/` | The 70-vertex solid with 88 faces: its data and the scripts that build, check and search it |
| `tools/small/` | One-off scripts of the exploration |

## Licence, sources, citation

- Licence: Apache License 2.0 ([LICENSE](LICENSE)). Material from other projects and the changes made to it are listed in [NOTICE](NOTICE).
- Where the files come from, what was left out and what was changed for publication: [PROVENANCE.md](PROVENANCE.md).
- To cite this repository: [CITATION.cff](CITATION.cff). Archived at Zenodo: [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24651398.svg)](https://doi.org/10.5281/zenodo.24651398)
  - All versions: <https://doi.org/10.5281/zenodo.24651398>
  - Version 0.1.0 (2026-11-29): <https://doi.org/10.5281/zenodo.24651399>
  - Version 0.2.0 (2026-12-02): <https://doi.org/10.5281/zenodo.24746953>
  - Version 0.3.0 (2026-12-02): <https://doi.org/10.5281/zenodo.24747879>
  - Version 0.4.0 (2026-12-02): <https://doi.org/10.5281/zenodo.24750191>
  - Version 0.5.0 (2026-12-03): <https://doi.org/10.5281/zenodo.24767413>
  - Version 0.6.0 (2026-12-06): <https://doi.org/10.5281/zenodo.24891623>
  - Version 0.7.0 (2026-12-08): <https://doi.org/10.5281/zenodo.24974582>
  - Version 0.8.0 (2026-12-08): <https://doi.org/10.5281/zenodo.24974592>
