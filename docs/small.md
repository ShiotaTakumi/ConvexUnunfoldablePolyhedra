# A smaller candidate and readable coordinates

A record of looking into whether the template (68 interior vertices) can be made smaller, and whether the coordinates can be made easier to read. Nothing written here is a proof. Unless noted otherwise, the numbers are computer results in the "first-order model"; where something was checked exactly, that is stated.

**The newest result is in Section 8.** For a cap with 41 interior vertices (44 vertices including the rim; the solid made by gluing four copies has 168 vertices), all the computer checks passed. The reasoning that leads there is collected in Sections 6 and 7. Sections 1 to 5 are records from before that.

## 1. The first-order model

In the limit of a strong squeeze (s → 0), a net cut along a forest is displaced from the plan by an amount of size s², and overlap is decided by the following data alone (the leading terms of Lemmas 2 to 6 of [proof.md](proof.md)).

- The plan points P_u and the curvature coefficients c_u (the area of the polygon formed by the gradients of the faces around vertex u. The angle deficit is s² c_u).
- Two faces A, B at a vertex v (B comes later counterclockwise, and the parent edge of v is not between them) are displaced by `d = J(Σ_{u∈W} c_u (P_u − P_v))`, where W is the set of vertices that hang from v through the edges between A and B. When d lies strictly inside the cone spanned by "the two rays of A and the reverses of the two rays of B", the faces overlap for all sufficiently small s.

A forest in which d does not lie strictly inside the cone for any triple (v, A, B) is called a "forest with no first-order overlap". This is only a decision of signs, so it can be computed exactly with rational numbers.

### Check

For the caps made of only the first 8, 10, 11 and 12 rows of the template, the number of forests with no first-order overlap (`python -m durer.fo count --rows n`, exact integer arithmetic) is 187, 1798, 4992 and 12,138. This agrees completely with the result of actually unfolding all forests at s = 2^-128 and counting (`output/proof/smalltest_n*.json`).

### Tools

| Tool | Contents |
|---|---|
| `python -m durer.fo` | Exact reference implementation. A depth-first enumeration that fixes the children vertex by vertex, and tests the vertices in the order in which their subtrees become fixed |
| `cpp/fo_search` (`fo_search`) | The same enumeration in double precision. Hill climbing that moves the points and heights to reduce the number of non-overlapping forests |
| `cpp/fo_search` (`fo_table`) | Reads a table that Python wrote from the exact values, and enumerates (for deeply nested coordinates, double precision is sometimes not enough) |
| `cpp/survivor_loop` (`fo_zdd`) | Repeatedly extracts forests from the ZDD of all rooted forests, turns the overlaps into clauses, and removes them from the ZDD. The sign decisions use MPFR (512 bits) |
| `python -m durer.recipe` | Treats the template as a table of "positions inside the triangle in which the vertex was born" (a recipe), and runs modified versions through `fo_zdd` |

`fo_zdd` examines only the interior vertices. With this rim, the faces around each rim corner fit within 90°, and no first-order overlap occurs at a corner (`fo.py` examines the corners too, and no overlap has ever appeared at a corner).

The clauses of `fo_zdd` are of two kinds, and have the same form as the leaves and seeds of Section 8 of [proof.md](proof.md).

- Leaf: for an overlapping triple (v, A, B), fix "whether it is in W" for the vertices in decreasing order of the contribution c_u |P_u − P_v|, and stop where it can be said that there is an overlap whatever the rest are.
- Seed: in the extracted forest, the path that follows the glued faces from A to B. Used when the path is short (8 edges or fewer by default) or when no leaf can be made.

## 2. Deciding the whole template again in a minute

When `fo_zdd` was run on the whole template (71 vertices, 4.5 × 10^41 rooted forests), 0 forests remained after 79 rounds, 632 extracted forests and about 55 seconds. The clauses used were 421 leaves and 563 seeds, 984 in total, which is 1/29 of the proof draft so far (27,585 leaves and 902 seeds).

These 984 clauses were checked as they are with the same checkers as before (`output/small/cover984/`).

- `python -m durer.certify`: in all four cells, 421/421 leaves and 563/563 seeds passed for every s with 0 < s ≤ 2^-72 (`certificate_s72_cell<k>.json`, interval arithmetic, exact. About 12 seconds per cell). At 2^-68, 4 leaves fail.
- `python -m durer.cover --leaves … --seeds …`: when all forests that satisfy a clause are removed with the ZDD, 0 forests remain (exact integer arithmetic).

So the part that the computer checks also closes with the 984 clauses. The side of the lemmas ([proof.md](proof.md)) does not change.

With the previous set of clauses, one clause failed at 2^-96, so the range in which the computer part passes widened from 2^-128 to 2^-72.

## 3. The structure of the template

How forests are killed was examined by extracting the "forests with no first-order overlap" of variants.

### Frame and detectors

The 68 interior vertices divide into 8 frame vertices, 4 sealing vertices and 8 detectors (7 vertices each) (8 + 4 + 56 = 68).

- Frame: r, V, upper_s, upper_F_s, upper_F_v, lower_s, lower_F_s, lower_F_v.
- Sealing vertices: upper_G_s, outer_s, lower_H_s, lower_G_s (one is attached to each detector. For the F detectors, the frame vertices upper_F_v and lower_F_v play this role).
- Detectors: the vertices whose names end in `_y`, `_y0`, `_y1` (8 of them), and the two pockets attached to each of them (the 3 vertices j, k, m).

### Pockets

A pocket (j, k, m) consists of a thin isosceles triangle (T, j, k) whose apex is a far vertex T, and m placed just outside the midpoint of the base jk. The neighbors of m are only j, k and one more vertex v.

- The base jk is almost perpendicular to the direction of T, and j and k are almost equidistant from T. So both base angles are slightly less than 90° (in the template, the cos is 2^-22 to 2^-70).
- If j and k both hang from T, m cannot be hung from j or from k (in either case, the angle with the parent edge is less than 90°). The chains k → j → T and j → k → T are impossible for the same reason.
- The only remaining destination is v, and if the cut edges of v are bunched on one side within 90° of the direction of the pocket, m cannot be hung from v either.

So a pocket finds the state "v cannot accept a light leaf in a certain direction" and kills the forest.

### A detector is a dilemma between two pockets

A `_y` vertex can only hang from the j of one of its two pockets, and the pocket it hangs from is saved (the cut edges of j open to the front and the back, so j can accept k and m). In the other pocket, j and k can only hang from T, and m has nowhere to go.

We removed one m, the last vertex of a pocket, and looked at 16 extracted forests with no first-order overlap for each (the rest were not counted). For all 16 pockets, j and k of the pocket whose m was removed hung from T, and `_y` hung from the j of the other pocket.

| Removed m | Parent of j, k (T) | Parent of `_y` |
|---|---|---|
| upper_G_gsm | upper_G_s | upper_G_gPj |
| upper_G_gPm | U | upper_G_gsj |
| upper_F_p11m | X | upper_F_p10j |
| upper_F_p10m | upper_F_v | upper_F_p11j |
| upper_F_p01m | upper_F_v | upper_F_p00j |
| upper_F_p00m | U | upper_F_p01j |
| outer_gsm | outer_s | outer_gPj |
| outer_gPm | Y | outer_gsj |
| lower_H_gsm | lower_H_s | lower_H_gQj |
| lower_H_gQm | Y | lower_H_gsj |
| lower_G_gsm | lower_G_s | lower_G_gPj |
| lower_G_gPm | V | lower_G_gsj |
| lower_F_p11m | Y | lower_F_p10j |
| lower_F_p10m | lower_F_v | lower_F_p11j |
| lower_F_p01m | lower_F_v | lower_F_p00j |
| lower_F_p00m | V | lower_F_p01j |

### The convention on directions

Seen from the cluster (around r and V), the three rim corners lie in nearly fixed directions (X at 243.5°, U at 330.5°, Y at 111.5°). The frame is positioned with its key angles slightly less than 90° (X and U: 87°; V and Y seen from r: 87°; U and upper_F_s seen from upper_s: 83°). A light leaf can be hung only in a direction 90° or more away from the parent edge, so the direction in which a frame vertex exits decides which detector dies.

## 4. Attempts to make it smaller (so far)

- Hill climbing from random points and heights (`fo_search search`, 4 to 8 interior vertices): the number of forests with no first-order overlap could only be reduced to 86 for 5 vertices, 181 for 6 vertices, 400 for 7 vertices and 857 for 8 vertices, and did not reach 0 (values found by an incomplete search in double precision. Not necessarily the minimum. No record was kept). With a greedy method that adds vertices one at a time, the number roughly doubles with each added vertex.
- Removing a whole group of the template (a frame vertex or a sealing vertex, and all rows stacked on it. 14 cases, `tools/small/group_drop.py`): in every case, forests with no first-order overlap appear.
- Rounding the coordinates: in a trial that rounds only one number of the recipe (barycentric coordinates and heights) to 20 bits (of the 204 cases, up to the 58 cases of rows 3 to 22. `output/small/sensitivity_b20.jsonl`), rounding a barycentric coordinate broke the property at r, V, upper_s, upper_F_s, upper_F_v, lower_s, lower_F_s, lower_F_v, lower_H_s, and at the anchors upper_G_y and lower_G_y. This is because, in barycentric coordinates, relations such as the isosceles condition (j and k almost equidistant from T) break when the underlying vertex is moved.

### Can it be reduced on the side of the solid?

The number of templates glued on cannot be reduced below 4; that is the limit of the present argument.

- Counting: let V_Q be the number of base vertices (the points where cells meet) and K the number of cells with a template glued on. For a cell to split into two or more pieces, the cut tree must contain at least one path that joins two base vertices through the interior of that cell. Paths of different cells do not cross in their interiors, and the whole is a tree, so at most V_Q − 1 cells split. Hence if K ≥ V_Q, a cell that does not split always remains. For a polyhedron V_Q ≥ 4, so this counting can be used when K ≥ 4, and the 4 faces of a tetrahedron are the fewest (if templates are glued on only 3 faces of a tetrahedron, a cut in which all 3 split remains as a combinatorial possibility).
- For the shape made by gluing 2 templates together along the rim (139 vertices), a cut remains in which the upper cap splits along a path joining two corners and the lower cap splits along a path joining a different pair of corners. When the template cut by "a forest that joins two corners through the interior" was examined in the first-order model (`fo_zdd --split`), non-overlapping forests were found immediately. Of the 80 extracted, 59 join U and Y, 11 join X and Y, and 10 join X and U; every pair occurs (`output/small/split/`). However, the test for this kind of cut is a prototype: it looks only at the interior vertices inside a piece, and it has not been compared with an exhaustive test. Whether this shape can actually be unfolded has not been checked.
- The shape that is just the template with a bottom face attached (71 vertices) can be unfolded, we think. During the review, a path was found that passes through all 71 vertices of the cap and uses no rim edge (from X through Y to U). Cutting along this path leaves no interior vertex in any piece, so each piece is just a polygon of the plan moved slightly.

Therefore, in the present form of the argument, making the solid smaller means making the template itself smaller.

### Why does a detector have 7 vertices?

We considered several shapes that trim the detector, and checked where an escape route appears (an examination by the first-order rules. What was checked by computer is only the variants with vertices or groups of the template removed).

- If only one pocket (3 vertices) is placed in the face (T, w, v), the first vertex placed is adjacent to w. If w accepts it, everything hangs from there and is saved. In the template, w is `_y`, and the only destinations of `_y` are the pockets.
- With `_y` and one pocket (4 vertices), `_y` hangs from the j of that pocket and is saved. The second pocket is there to punish this.
- In a shape that uses `_y` as a base vertex of both pockets (5 to 6 vertices), a vertex of one pocket hangs from `_y`, opens the cut edges of `_y`, and saves the other pocket. In the template, the two pockets and T all lie in the same direction (forward) as seen from `_y`, so this does not happen.
- The F group places a detector at each of the two exits (X and U, 87° apart) of one vertex (F_s). If it exits through one, the detector of the other dies. A shape with only one detector between the two exits lets F_s exit through that detector, so it only creates a new exit.

In a coarse model that treats the frame as points and the detectors as "things that watch exits" (`tools/small/game.py`), with the 6 frame vertices of the template (r, V, upper_s, upper_F_s, lower_s, lower_F_s) and 8 detectors, 486 of the 488 forests of the frame are killed (the remaining 2 are due to the coarseness of the model). The number of vertices is 6 + (1 + 7) × 4 + (1 + 14) × 2 = 68, which matches the template. With the same model, random placements with a frame of 2 to 4 vertices (about 10,000 cases) were examined, but no placement that kills all forests was found. However, this model cannot solve the template itself either, so we cannot say "there is none" (the numbers in this paragraph are values seen by running the script; no result file was kept).

### What was tried by rebuilding from parts

We made a tool that places the detectors and the frame by formulas (`python -m durer.gadget`, Section 6 of [coordinates.md](coordinates.md)), and rebuilt the template from parts. The rebuilt cap has 0 forests remaining in the first-order model, and the interval-arithmetic and ZDD checks also pass. With the same parts, several shapes with fewer vertices were built and tried (`tools/small/design.py`, first-order model).

| Shape | Interior vertices | Result |
|---|---|---|
| Remove the level of upper_F_s and lower_F_s, and attach the detectors of the two exits directly to upper_s and lower_s | 50 | Non-overlapping forests appear (when r → Y, lower_s can hang from r) |
| Place the vertex that corresponds to a satellite directly next to r (remove upper_s and lower_s) | 50 | Non-overlapping forests appear (r can exit through that vertex in the direction of X) |
| Drop the sealing vertices of upper_G and lower_G, and use upper_F_s and lower_F_s as the apex of the second pocket | 66 | Non-overlapping forests appear (a vertex of that pocket hangs from F_s and opens the cut edges of F_s) |
| Drop the sealing vertex (F_v) of the F detectors, and use the other exit as the apex of the second pocket | 66 | No face is left in which to place the second detector, so it cannot be built |
| Remove one detector, and change the remaining exponents and the position of V at random (`tools/small/omit_search.py`, 36 runs for each) | 60, 61 | With lower_G removed, all 36 runs failed (in 26, non-overlapping forests appear; in 10, it cannot be built). The other 7 had not finished as of the morning of 2026-11-29 |

The reasons for the two-level structure of the template that can be read from this are as follows.

- upper_F_s (a satellite) serves to shift the "center of gravity" of the subtree beyond upper_s in the direction of X. Seen from r, the branch of upper_s is then the same as if it lay in the direction of X (the direction of the parent of r), and it cannot be hung from r when r → X. lower_F_s plays the same role for the direction of Y. The fact that the effects (curvature × distance) of the two satellites are almost equal is also used.
- upper_s and lower_s are placed in the narrow range between U and V as seen from r (327.5° and 27.5°). In this way, the cases where r exits through them are watched together by a single detector of r (lower_H, in a direction about 45° from r. 46.4° in the template, 43.0° in the cap built from parts). If a satellite is placed directly next to r, r has more exits, and one detector can no longer watch them.
- The sealing vertex serves to keep a vertex that carries a detector from being used as "the apex of a pocket".

Within what was tried, no place was found where this structure can be trimmed, not even by one vertex or one sealing vertex. Our present view is that, to make a smaller counterexample candidate, the logic of the frame itself has to be replaced by a different one.

(Addendum) After this, the logic of the frame was rewritten in the form of rules (Sections 6 and 7), and a cap with 41 interior vertices that has a single "half" was made (Section 8).

## 5. How to read the coordinates

In the coordinates with "`_y` as the origin and the direction of T as the axis", the vertices of a detector are almost powers of 2. For example, the upper_G detector (the axis is the direction of U, and the unit of length is the distance to U):

| Vertex | Along the axis | Perpendicular |
|---|---|---|
| upper_s | −2^-31 | (almost 0) |
| upper_G_y | 0 | 0 |
| upper_G_gsj, gsk, gsm | +2^-99 | almost 0, +2^-114, +2^-115 |
| upper_G_s | +2^-64 | (almost 0) |
| upper_G_gPj, gPk, gPm | +2^-34 | almost 0, −2^-69, −2^-70 |

The 168-bit coordinates are this nesting (2^-115 at the deepest) written as it is in a single number.

The coordinates rewritten with this reading are in [coordinates.md](coordinates.md). There are two versions: a table of rules for each vertex (of the 136 numbers, 121 are a single power of 2), and a short table of 8 frame vertices and 8 detectors. For both, the computer checks pass up to the solid with four copies glued.

## 6. The rules that kill forests

The rules found by reading the forests of the template are collected here. Each one restates the overlap condition of the first-order model (Section 1) in a special case. Rules 1 and 2 can be derived from the condition of Section 1 (the derivation of Rule 1 is written below. Rule 2 comes out in the same way). Rule 3 is what was seen by examining small real caps exhaustively. Rule 4 is a condition that comes from how the parts are placed, and Rule 5 is a consequence of Rule 2 (during the design of Section 8, some of the forests that `fo_zdd` found were exactly of that kind).

"Direction" means direction in the plan, given as an angle seen from the vertex v. The "weight" of a vertex u is c_u (the curvature coefficient), and the "effect" of u seen from v is c_u |P_u − P_v|. The "sum of effects" of a branch that hangs from v is the sum (a vector) of c_u (P_u − P_v) over the vertices u of the branch.

### Rule 1 (branches)

Let c be the direction of the parent of v. If the sum of effects M of all the child branches of v has a positive component in the direction of c (the angle between M and c is less than 90°), the forest overlaps.

Derivation: let A be the face immediately counterclockwise of the parent edge of v, and B the face immediately clockwise of it. Going counterclockwise from A to B, all the child edges of v are included. The displacement is d = J(M), and the cone spanned by the rays of A and the reverses of the rays of B becomes "the half-plane to the left of c". d lies inside it when M is less than 90° from c.

### Rule 2 (light leaves)

Hang from v, in the direction g, a leaf whose effect is much smaller than that of the other cut edges. If the cut edges of v (the parent edge, and the child edges heavier than that leaf) are all less than 90° from g and on the same side of g, there is an overlap. Conversely, if the cut edges lie on both sides of g, or if even one of them is 90° or more away, this leaf causes no overlap.

- A vertex whose only cut edge is the parent edge cannot accept a light leaf in a direction less than 90° from the direction of the parent (an open half-plane).
- A direction between two cut edges can always be accepted.
- Things lighter than the leaf are not counted. So the decision goes "heaviest first": once a heavy leaf is accepted, its edge is a cut edge for the leaves lighter than it.

### Rule 3 (a detector is also a door)

A detector (an anchor y and two pockets, Section 3) kills the forest when v cannot accept a light leaf in the direction g. However, it does not kill in the following two cases (it "opens").

- v itself exits through the detector. v does not hang directly from the sealing vertex S; it hangs from the anchor or from a vertex of a pocket.
- A heavy branch enters v through the anchor of the detector (S, carrying a heavy branch, hangs from y, and y hangs from v).

Check on real caps (`tools/small/opener_test.py`, exact integer arithmetic): for a cap with only r and one detector (9 interior vertices, 268,181 rooted forests), all forests with no first-order overlap were listed. With the detector placed in the direction of U, there were 3,052 non-overlapping forests, and the parent of r was only Y (2,870 forests) or the anchor or a pocket vertex of the detector (182 forests). There were 0 forests in which r hangs from X or U (less than 90° from the direction of the detector) or from the sealing vertex itself. With the detector placed in the direction of Y or of X, the pattern was the same.

The second case (entering through the anchor) was found from the forests that `fo_zdd` found during the design of Section 8.

### Rule 4 (the condition for a pocket to fit)

To place a pocket with apex T in the face (T, y, v), T and v must be more than 90° apart as seen from y (because the base is perpendicular to the direction of T and extends toward the side of v). This is also the other side of Rule 3: if the pocket can be placed, v can exit to T through that pocket.

### Rule 5 (two detectors on the same vertex)

If two detectors with different directions are placed on the same vertex v, then in a forest where the heavier one is accepted, the lighter one hardly ever dies ("heaviest first" in Rule 2). To avoid depending on the order, one of the following is done.

- The F pair of the template: the two detectors are pointed at two exits that are less than 90° apart. Exiting through one kills the other.
- A sealing vertex S is shared, and one detector is placed on each side of the edge v–S (Section 8). The two directions are almost the same, so if v is a leaf both die, and if v exits through one, the other dies.

## 7. The frame game

With Rules 2 and 3, a detector can be replaced by a single "rule", and a design can be examined with the frame alone (`python -m durer.frame`, `fo_frame` in `cpp/fo_search`).

- A small cap with only the frame and the sealing vertices is built, and all of its rooted forests that have no first-order overlap are listed (exact integer arithmetic. The positions and the weights are those of the real cap).
- A detector (v, S) kills the forests in which "the parent of v is not S, and the cut edges of v are all less than 90° from the direction of S and on the same side". Detectors on the same vertex are looked at heaviest first, and an accepted one is counted among the cut edges. The second case of Rule 3 and the shared case of Rule 5 are also included.
- If every forest either overlaps at the frame or is killed by some detector, the design "passes on the model".

This is a model of the real cap, not a decision. A design that passes is then run through `fo_zdd` with the detectors actually placed. In the course of Section 8, two designs passed on the model and did not pass on the real cap, and each time the model was corrected.

### Check on the template

For the frame (8 frame vertices and 4 sealing vertices) of the cap built from parts (Section 6 of [coordinates.md](coordinates.md)), 128,556 of the 8,351,001 rooted forests have no first-order overlap, and all of them are killed by the rules of the 8 detectors. If one detector is removed, forests remain whichever one is removed (upper_G 1,488, outer 972, lower_H 7,071, lower_G 1,377, the two of upper_F 744 each, lower_F_Y 810, lower_F_V 882).

### The logic of the template

For the frame of the cap with coarsened exponents (Section 8 of [coordinates.md](coordinates.md)), all "forests that only that detector kills" were extracted (`tools/small/frame_roles.py`, `output/small/frame_roles.json`). The logic that can be read from them is as follows.

- r, upper_s and lower_s are at almost the same point (at a distance of 2^-20 to 2^-24). upper_F_s and lower_F_s (the satellites) are about 2^-8 away from there, in the directions of X and Y. So when upper_s hangs from r and upper_F_s hangs from upper_s, that branch seen from r has an edge direction close to U (327.5°) and a sum of effects whose direction is close to X (243.5°). For the lower half, the edge direction is close to V (27.5°) and the sum of effects is close to Y (108°).
- The detector of r (lower_H) kills the forests in which r exits "sideways" (to U, V, upper_s, lower_s). The edges of the two branches are bunched near U, so even when the branches hang from r, the cut edges of r fit within 90°.
- If r exits to X, the upper branch cannot hang from r (Rule 1. The sum of effects points toward X). If r exits to Y, the lower branch cannot hang. The effects of the two branches are almost equal, and even if both hang, the sum is less than 90° from both X and Y.
- The half that cannot hang dies by its own detectors. If upper_s becomes a leaf, upper_G kills it; if upper_F_s becomes a leaf, the two detectors of upper_F kill it. If upper_s exits through upper_G, upper_F_s can no longer hang from upper_s (Rule 1), becomes a leaf, and dies.
- V serves as an "artificial corner" for the lower half. The structure of a half (the G detector sees both the direction of the satellite and the direction of the other corner within 90°. The two F detectors watch each other) needs two exits that are less than 90° apart. Around r, only X and U (87°) are like that, so the lower half has the additional vertex V, with V and Y 85° apart.
- outer is the detector of V. V is heavy, so if V hangs from the cluster, the upper branch can hang even when r exits to X (the sum of effects moves away from X). outer kills those forests.

So, of the 8 detectors, 4 (the 3 of the lower half and outer) and V are there for "the third exit of r (Y)".

### Search on the model

- Hill climbing that removes one detector from the frame of the template and moves the remaining positions and heights (`tools/small/frame_omit.py`, 600 seconds for each): the number of surviving forests was 261 at the lowest (with lower_H removed), and did not reach 0 (the others were 396 to 873. An incomplete search in double precision).
- Hill climbing with 3 to 6 detectors attached to a random frame (3 to 6 vertices) (`tools/small/frame_random.py`, 216 cases, 75 seconds each): the lowest was 27 forests.

The result so far is that it is not found at random; the design of the next section was built from reasoning.

## 8. The small cap (41 interior vertices; the solid has 168 vertices)

`python -m durer.unit`. The results are in `output/small/unit/`; they are rebuilt with `make unit` (about 2 minutes).

### The idea

The upper half of the template blocks, among the exits of r, X and U by Rule 1 (the sum of effects points toward X and is 87° from U). The lower half, V and outer are there for the remaining exit Y.

So we use only one branch, and point its sum of effects in **a direction less than 90° from both U and Y** (between the two corners). Then Rule 1 blocks U and Y, and the remaining exit X can be handled by the detector of r: if the edge direction of the branch is set right next to U, it is less than 90° from X (88.1°), so even when the branch hangs from r, the cut edges of r fit within 90°.

With this, the two exits of the satellite F (U and Y) are 140° apart, so the F pair of the template (the first case of Rule 5) cannot be used. Instead, the sealing vertex of F is placed between U and Y, and one detector is placed on each side of it (the second case of Rule 5).

### Structure

6 frame vertices and 5 detectors (7 vertices each), so 6 + 35 = 41. The figure below is a sketch of the frame (not to scale. The black dots are r, s and F, the white dots are the sealing vertices, the squares are the detectors, and the dashed arrow is the direction of the sum of effects of the branch seen from r).

![Sketch of the frame](img/unit_frame.svg)

| Vertex | Location | Role |
|---|---|---|
| r | (7/32, 7/16) (the same as r of the template) | Center |
| s | r + 2^-20 (U − r) + 2^-25 (Y − r) | Right next to r. At 331.5° seen from r (U is at 330.8°, X at 243.4°) |
| F | s + 2^-8 (U − s) + 3·2^-9 (Y − s) | Satellite. At 41.9° seen from s (71° from U, 69° from Y) |
| S_r | On the edge s–Y, very close to s (face r, s, Y) | Sealing vertex of r. At 332.3° seen from r |
| S_s | On the edge s–U, very close to s (face r, U, s) | Sealing vertex of s, and also the sealing vertex of the second detector of r |
| S_F | Between U and Y as seen from F (face F, U, Y) | Sealing vertex of F |

| Detector | Watched vertex | Sealing vertex | Far vertex | Forests it kills |
|---|---|---|---|---|
| D_r | r | S_r | s | r exits to X, and the branch (s and F) hangs from r |
| D_q | r | S_s | U | r exits through D_r (including the case where it then goes under s) |
| G_s | s | S_s | U | s hangs from F as a leaf |
| D_F1 | F | S_F | Y | F exits to U or Y as a leaf. F exits through D_F2 |
| D_F2 | F | S_F | U | The same. F exits through D_F1 |

A detector has its anchor placed just in front of the sealing vertex (on the side of the watched vertex), with one pocket pointed at the sealing vertex and the other at the "far vertex" (parts of `durer.gadget`. The far vertex is chosen so that Rule 4 holds).

The case analysis is as follows (in the frame game, of the 2,397 forests, all 521 with no first-order overlap are killed. If one detector is removed, 18 to 50 forests remain whichever one is removed).

- r exits to U or Y: the branch cannot hang from r (Rule 1). The same holds when r exits through D_r or D_q (both directions are less than 90° from the sum of effects of the branch).
- When the branch cannot hang, the branch dies by itself: by D_F1 and D_F2 if F is a leaf, by G_s if s is a leaf of F. If s exits through G_s, F cannot hang from s (Rule 1) and becomes a leaf.
- r exits to X and the branch hangs from r: D_r.
- r exits into the branch (r → s): the only cut edge of r is the one in the direction of s, and D_r kills.
- r goes through D_r and under s: D_r opens, but the cut edge of r is less than 90° from the direction of D_q, and D_q kills. The reverse is the same.

### Why 34 vertices were not enough

At first a design without D_q (34 interior vertices) was tried.

- The shape with the sealing vertex of G_s on the edge s–U, the same as now: 25 forests remained in the frame game. All of them are forests in which "r exits through D_r, goes along S_r to get under s, and s hangs from F". D_r is open, and seen from G_s, the cut edges of s (the direction of F and the direction of S_r) do not fit within 90°.
- The shape with the sealing vertex of G_s next to S_r (between S_r and r as seen from s): the frame game gave 0 forests, so the real cap was built. The first time, the order of the weights of the two detectors of F was reversed and forests remained (Rule 5. Fixed by changing the F detectors to the present placement). The second time forests remained again, and all 40 extracted were forests in which "r exits through D_r and enters s along the sealing vertex and the anchor of G_s" (the second case of Rule 3 was found here).

To block these forests with G_s, the sealing vertex of G_s has to be placed, as seen from s, less than 90° from both "the direction of F" and "the direction from which the branch of r comes in", and on the same side of both. There are two such places. One is the second shape above (next to S_r), where the anchor is passed through. The other is next to F; this was not built, but s should then be able to go through G_s and get under F. From a face that is neither of these (between r and U as seen from s), the angle is not enough: the sum of effects μ of the branch must be less than 90° from U, and s is beyond U as seen from r (e > U), so μ < U + 90° < e + 90°, which is 90° or more away from the direction of r (e + 180°). We think this inequality comes out in the same form even if the rim triangle or the position of r is changed (this paragraph is an examination by reasoning; only the two shapes above were checked by computer).

So one more detector (D_q) was placed on the side of r, to block the exit through D_r itself. D_q shares its sealing vertex with G_s, so the increase is 7 vertices.

### Computer checks (2026-11-29)

The cap is rounded to the same grid as the template (plane 2^-168, height 2^-296). The distance between the two closest vertices is 2^-73.2, and the smallest prominence is 2^-205.5.

| What | How | Result |
|---|---|---|
| The rooted forests of the cap (44 vertices, 83 faces, 126 edges) | Matrix-tree theorem and ZDD | 10,460,311,329,042,987,930,029,824 forests (about 1.0 × 10^25) |
| In the first-order model, no non-overlapping forest remains | `fo_zdd` (sign decisions with MPFR, 512 bits) | 0 forests remain. The clauses are 353 leaves and 546 seeds |
| The solid (168 vertices, 332 faces, 498 edges) is closed and strictly convex, the cells touch each other only along the 6 edges of the tetrahedron, and each cell has the same numbering as the cap | Integers (`durer.solid_of`) | All passed (`solid/checks.txt`) |
| The clause inequalities (C1) to (C4) | `durer.certify` (interval arithmetic, exact) | In all four cells, 353/353 leaves and 546/546 seeds passed for every s with 0 < s ≤ 2^-128 (the margin is at least 2^-38.0 times \|D⁰\|) |
| The clauses cover all forests | `durer.cover` (ZDD, integers) | 0 forests remain |

This is the part that corresponds to "what the computer checks" in [proof.md](proof.md); on the side of the lemmas, the same ones are used. **The lemmas have not been checked by a person, so for this solid too the status is "the computer part of the proof draft passes".**

Checks separate from the proof draft:

- For 2 random forests, all pairs of faces that share a vertex or an edge were actually unfolded (Python decimal, s = 2^-128, 400 digits) and compared with the certificate (`durer.certify_selftest`, cell 0). Of the 1,257 pairs that do not actually overlap, the certificate passed 0. Of the 197 pairs that overlap, the certificate also passed 196.
- A search by actual unfolding, without the first-order model (`survivor_loop`, s = 2^-128, MPFR 1280 bits): it starts with no clauses, and repeatedly extracts forests that remain in the ZDD and unfolds them. 20,464 forests were extracted for the cap and 20,544 for cell 1, and all of them overlapped (0 pairs with an ambiguous overlap decision). This search learns only paths (seeds), so about 1.4 × 10^17 forests (upper bound) remain, and the number has not come down to 0. It was stopped partway (`selftest/real_loop.json`).
- The same set of clauses passes in all four cells up to 0 < s ≤ 2^-48. At 2^-44, 4 leaves fail (seen in cells 0 and 1). The recorded certificate is the one for 2^-128; whether to widen the range will be decided after the lemmas are checked.

### Coarsened exponents

Keeping the same structure, a descent was run that lowers the exponents of the formulas one at a time and checks with `fo_zdd` each time (`tools/small/unit_descend.py`, 3 passes).

| Exponent | Original | Coarsened |
|---|---|---|
| Distance of s from r (2^-a) | 20 | 14 |
| Tilt of s (2^-(a+tilt)) | 5 | 4 |
| Distance of F from s (2^-b) | 8 | 5 |
| Distance of S_F from F (2^-sf) | 10 | 4 |
| Position of the anchor (eta, zeta) | 9, 6 | 6, 3 |
| Position of the pocket (f) | 20 | 7 |
| Width of the pocket and displacement of j (bf, dj) | 16, 20 | 2, 2 |

In the coarsened cap (`python -m durer.unit certify --shallow`, `output/small/unit_shallow/`), the distance between the two closest vertices is 2^-46.8 (originally 2^-73.2), and the smallest prominence is 2^-113.4 (originally 2^-205.5). For the rounded cap, `fo_zdd` leaves 0 forests (301 leaves, 1,283 seeds), the interval arithmetic passes in all four cells for every s with 0 < s ≤ 2^-40, and the cover also leaves 0 forests. At 2^-32, 1 leaf fails in cells 0 and 1.

The descent is a greedy method that lowers one exponent at a time, so this is not necessarily the coarsest. For every exponent, lowering it by one more from here leaves forests.

### Not yet done

- Checking the lemmas (the same as for the original solid).
- Whether it can be made smaller. With this shape (a center and one branch), none of the 5 detectors can be removed (in the frame game, removing one leaves forests). On the real cap too, whichever one of the 41 interior vertices is removed, forests with no overlap in the first-order model appear (see "What was tried beyond this" below). That one detector has 7 vertices has also not been changed so far (Section 4). Whether another shape exists is not known.
- The position of r and the rim triangle are used as they are in the template (r = (7/32, 7/16), a right isosceles triangle). No trial that changes them has been made.

### What was tried beyond this

On the real cap, the 41 interior vertices were removed one at a time (the convex hull of the remaining points. The vertices stacked on the removed vertex stay where they were), and we looked at whether non-overlapping forests appear (first-order model). **Whichever of the 41 vertices was removed, a non-overlapping forest appeared.** With this shape as it is, the number of vertices cannot be reduced by one.

There are three tools.

- `tools/small/unit_minimal.py`: narrows down with `fo_zdd` until one forest is found (sign decisions with MPFR, 512 bits). It takes 2 to 90 minutes for each vertex, and was cut off at 90 minutes.
- `tools/small/unit_local.py`: fixes most of a forest that has already been found, and tries all choices of parent only for the vertices around the removed vertex (the integer computation of `durer.fo`, exact). It finishes in a few seconds to a few minutes, but when nothing is found, nothing can be said.
- `tools/small/unit_removal.py`: collects the forests found into one file (`output/small/unit/removal.json`) and checks them again exactly, one by one (`make unit-removal`, about 3 minutes). What is checked is "that it is a rooted spanning forest of the reduced cap" and "that there is no overlap in the first-order model", and all 45 forests passed.

Results (2026-11-29):

- For 37 vertices, `fo_zdd` found a forest. These are r and F of the frame, the sealing vertices S_r, S_s and S_F, all 7 vertices of each of the detectors D_q, G_s, D_F1 and D_F2, the anchor D_r_y of D_r, and the pocket of D_r on the side of s (D_r_gPj, gPk, gPm).
- For the pocket of D_r on the side of the sealing vertex (D_r_gsj, D_r_gsk, D_r_gsm), `fo_zdd` did not reach a decision in 90 minutes, but `unit_local.py` found a forest within 2 seconds. It is the same whether 1 vertex is removed or 2 or 3 vertices are removed together (7 cases in total), and the forests are as in the "dilemma" explanation of Section 3: r exits to X with s and F hanging from it, the anchor D_r_y hangs from the j of the remaining pocket (D_r_gPj) and saves that pocket, and the remaining vertices of the pocket that lost vertices hang from S_r.
- For s too, `fo_zdd` did not reach a decision in 90 minutes, but `unit_local.py` found a forest (starting from the forest for the removal of G_s_gsm, the parents of the 14 vertices of D_r and G_s were varied. About 6 minutes). Without s, F exits through D_F1, and r can exit to Y without F hanging from it.

Hence making one detector smaller than 7 vertices is also not possible, for D_r, in the shapes where the pocket on the side of the sealing vertex has 1 to 3 fewer vertices (the detector then has 4 to 6 vertices).

All that can be said here is that "a shape with one of these 41 vertices removed still has forests with no overlap in the first-order model". For such a shape, the method of this proof draft (killing all forests in the first-order model) cannot be used. Whether the cap cut along such a forest really unfolds without overlap at a fixed s has not been checked. Whether a cap with 40 or fewer vertices can be made with a different placement is also not answered by this.

What was tried beyond that all ran into the same kind of dead end. Each is an angle inequality that comes from "r is inside the triangle (the three exits do not fit in a half-plane)", and we think it does not go away when the shape of the rim or the position of r is changed (this paragraph is an examination by reasoning).

- Making do with one pocket (place the outer neighbor w, the w of the face (T, w, v) in Section 4, in almost the same direction as the apex T, to close the escape route): the pocket lies inside the face (T, w, v), so the width of the base can only be smaller than the apparent displacement between w and T. What is needed is the opposite (the displacement smaller than the margin of the base angle).
- Blocking "the forests in which r gets under s" with G_s as well: see "Why 34 vertices were not enough" above.
- Blocking what lies beyond the door of D_r (connecting it only to vertices that cannot carry r): the sealing vertex of D_r has to be in the direction right next to the edge of s. A face in that direction always has s as a corner, and the sealing vertex falls inside the circle whose diameter is the segment rs. So the sealing vertex can hang from s while carrying r.

On the side of the solid too, this counting does not allow fewer than 4 cells (this is a counting argument, not a computation). Let |R| be the number of vertices on the boundaries between cells and K the number of cells. At most |R| − 1 cells split, so K ≥ |R| is needed, and by Euler's formula the number of boundary edges is at least 2|R| − 2. In a planar graph this holds when |R| ≥ 4, and if |R| = 4 it is the tetrahedron (this extends the counting of Section 4 to cells that are not triangles).
