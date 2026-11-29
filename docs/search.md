# Searching for overlapping paths and counting with ZDDs

This document summarizes the pipeline and the tools that count which of the rim-rooted forests ([template.md](template.md), Section 5) unfold without overlap. The ideas are based on two tools by Shiota.

- RotationalUnfolding (Shiota–Saitoh, TCS 2024): three phases that enumerate partial nets (paths of faces) by rotational unfolding, remove isomorphic ones, and decide overlap exactly with SymPy. It assumes that the faces are regular polygons (the input is only `gon`), so a version that reads the coordinates of the vertices was newly written in `cpp/mope_search/`.
- CountingNonoverlappingUnfoldings (CCCG 2025): it takes the edge sets of overlapping partial nets (MOPEs), counts spanning trees with a ZDD, and removes the trees that contain a MOPE (Phases 4 to 5). It does not depend on the shape, so its binary is borrowed as it is (it is fetched into `third_party/CountingNonoverlappingUnfoldings` by `make deps`; the location can be changed with the environment variable `COUNTING_REPO`).

## 1. The pipeline

`python -m durer.search --squeeze-log2 K --prec P [--max-len L]` does the following in order. The results go to `output/template/K<K>_P<P>[_L<L>]/`.

1. `cpp/mope_search` unfolds the cap with squeeze s = 2^-K using P bits, and enumerates the minimal overlapping paths (`paths.jsonl`, `search.json`).
2. For each path, the set of the edges that stay glued (the `edge_id` of the second and later faces) is formed, duplicates are removed, and the 2 lines that force the 2 rim edges are added at the top (`edge_sets.jsonl`).
3. `spanning_tree_zdd` of Counting builds the ZDD of the rim-rooted forests, removes the forests in which all edges of some line are glued (none of them is cut), and counts the rest (`count.json`).

The recorded paths are also checked with a different implementation by `python -m durer.verify_paths` (Section 8).

Phase 2 of RotationalUnfolding (removal of isomorphic ones) and Phases 1 to 3 and 6 of Counting are not used. Every face is taken as a base face and no branch is pruned by symmetry, so isomorphic nets need not be added back. Phase 6 (Burnside's lemma) gives the number of non-isomorphic ones, and is not needed to see whether the number is 0.

## 2. The unfolding computation

- For each face an orthonormal frame is taken. The origin is the first vertex, e1 points toward the second vertex, and e2 is the counterclockwise direction within the face, seen from above. The local coordinates of the 3 vertices (complex numbers) are stored.
- When adjacent faces f and g share the edge u-v, the map `z ↦ c z + d` that takes the local coordinates of g to the local coordinates of f is built in advance. c is built by projecting the 3-dimensional edge vector `v − u` onto both frames. This difference is computed exactly from the coordinates, so the rounding error is not amplified even for a short edge of `2^-115`.
- The maps are composed along the path (`α_g = α_f c`, `β_g = α_f d + β_f`), and only the image of the new vertex is computed. The images of the 2 shared vertices are inherited unchanged from the previous face. Therefore, for a path that goes around a vertex, the image of the center is the same bit for bit.
- That this computation is correct is checked by the agreement between the rotation angle after one turn around a vertex and the angle deficit ([template.md](template.md), Section 6; `make check`).

## 3. The overlap test

Whether the interiors of two triangles intersect is tested with separating axes. If one of the lines of the 6 edges separates the two triangles, they do not overlap (touching only on the boundary is not counted as an overlap).

1. First the test is done in double, with an upper bound on the error. It is decided here only when the triangles are certainly separated. The error of a coordinate is taken as `δ = 2^-52·M` (M is an upper bound on the size of the coordinates of the 6 points), and the upper bound on the error of the orientation value as `8δ(|u|₁ + |w|₁) + 64δ² + 2^-50·|u|₁|w|₁`. Even when 2 points are so close that double cannot distinguish them, this bound is positive, so the decision is passed to the next stage.
2. If it is not decided, the test is done with P bits. The differences `q − p` and `b − p` are taken in multiple precision. The orientation value `orient(p, q, b)` is trusted only when its absolute value exceeds `2^(−P+33)·(|q−p|₁ + |b−p|₁) + 2^(2(−P+32))`. If b has the same image as p or q (bit for bit), the value is taken as 0.
3. If a separating line is found using trusted values only, the result is "no overlap". If for every line there is a vertex that is certainly on the other side, the result is "overlap". Otherwise the result is "ambiguous".

(In the first version, of 2026-11-28, the length `|q−p|₁` was taken from the difference of the double coordinates. When 2 points were closer than 10^-17, the difference collapsed to 0, and the tolerance could become too small. Only the results after the fix are kept. Before and after the fix, the number of remaining forests was the same for lengths 8, 12 and 16.)

An "ambiguous" result is counted in `ambiguous_tests` of `search.json`, the path is written to `ambiguous.jsonl`, and it is treated as no overlap (the branch is continued; no tree is removed by mistake).

When the result is overlap, the log2 of the depth of the overlap (the minimum, over the 6 lines, of the distance by which a vertex goes beyond the line) is written to `depth_log2`.

## 4. Recorded paths and the stopping rule

From the base face f0, the path is extended one face at a time to an adjacent face that is not yet used (depth-first). When a new face fk is placed, the following is decided.

- It overlaps one of f1 to f(k−2): stop. Do not record.
- Otherwise, it overlaps f0: record and stop.
- Neither: extend further.

A path recorded in this way is a "minimal overlapping path": only its two ends overlap, and no other pair (except neighbours) overlaps. If the whole net (a forest) overlaps, take among the overlapping pairs a pair whose path in the tree is shortest. Then that path is minimal, and it is recorded when one of its ends is taken as the base. Therefore, removing the forests that contain a recorded path removes exactly the overlapping forests (as long as the numerical tests are correct).

A path is found from either of its two ends, so only those with `f0 < fk` are written.

## 5. Output format

One line of `paths.jsonl` has the same form as `exact.jsonl` of RotationalUnfolding.

- `faces[i]`: `face_id`, `gon` (3), `edge_id` (for i ≥ 1, the edge shared with the previous face; for i = 0, the edge shared with the face i = 1), `x` and `y` (the centroid of the unfolded triangle), `angle_deg` (the rotation angle of the local frame of the face). x, y and the angle are doubles, and are for drawing.
- `base_pair`: `base_face` and `base_edge`. `symmetric_used` is always false.
- Added fields: `overlap` (`kind`, `with_face_index`, `depth_log2`) and `numeric` (`prec_bits`, `squeeze_log2`).

## 6. Precision

- Reading the coordinates exactly needs at least 640 bits (X has up to 169 bits, H up to 301 bits). A smaller P is not accepted.
- The angle deficits are between `2^-28` and `2^-323` at s = 1, and become smaller in proportion to s². The depths of the overlaps found at s = 1 with 1024 bits are between `2^-48` and `2^-424`. At s = 2^-K, as a guideline, `P ≥ 1024 + 2K` is used.
- For numerical results, it is checked whether they stay the same when the precision is changed (for example, P and 2P). At s = 1 and length at most 12, the edge sets of the paths agreed completely between 1024 bits and 2048 bits, and there were 0 ambiguous results.
- This is floating-point computation with rounding, not interval arithmetic. So the results are "numerical only".

## 7. The size of the search

There are very many paths that grow long without overlapping any face, and enumerating all of them is not practical. The pruning of RotationalUnfolding (prune if the base face cannot be reached even after adding the diameters of the unused faces) also has almost no effect on this cap, because the sum of the diameters of the faces is much larger than the size of the cap.

`mope_search --probes N` estimates the size of the search tree with Knuth's estimator. From the root it descends by choosing at random among the children that can be continued, and adds the product of the numbers of such children as the weight. The expected value equals the total size of the search. At s = 1 with 1024 bits, with 100 probes for each of the 137 faces, the results are as follows (`output/template/estimate_K0_P1024.json`, seed 12345).

- Nodes of the search tree: 1.2 × 10^15 in total. Per base face the number varies widely, from 10^5 to 10^14. With another seed (999) it is 1.8 × 10^17.
- Recorded paths: 6.8 × 10^10 (with the other seed, 1.6 × 10^7).
- The longest path seen has 83 faces.

The spread of the estimates is large, but in order of magnitude the search has at least 10^15 nodes, and there are at least 10^7 minimal overlapping paths. The speed of the search is about 37,000 nodes per second, so it does not finish. Even if it finished, the ZDD binary performs a subset operation for each line, so it cannot handle this many paths.

## 8. Checking the recorded paths with a different implementation

`python -m durer.verify_paths <paths.jsonl>` unfolds the recorded paths once more with a different implementation, and tests whether the faces at the two ends overlap.

- The way of unfolding is different. Each face is rotated in 3 dimensions around the shared edge so that the normals are aligned (Rodrigues' formula, composed as rigid motions in 3 dimensions).
- The computation uses Python's decimal (500 digits by default, about 1660 bits).
- The overlap test is the same separating-axis method, and the tolerance is a factor of `10^-(digits−60)`.

The result is `verify.json` in each directory. This is also a numerical computation, not interval arithmetic.

## 9. The loop that adds paths from the remaining forests (`survivor_loop`)

Instead of enumerating all paths, the effective paths are learned from the forests that still remain. `cpp/survivor_loop/` repeats the following.

1. The ZDD of the rim-rooted forests (after the removals by the lines of edge sets given at the start and by the case split of `--branch-filters`; Section 10) is held in memory, and B forests are sampled uniformly from it (`--batch`). The sampling chooses a branch in proportion to the number of forests below each node (a double).
2. For each sampled forest, the whole cap (137 faces) is unfolded along the glued edges, and all 9180 pairs, excluding glued neighbours, are tested for overlap. Among the overlapping pairs, the path of a pair whose path in the tree has the fewest faces is taken (`--per-sample` decides how many paths are taken at most). If there were an overlapping pair in the middle of that path, its path would be shorter, so this path is a minimal overlapping path. The path is unfolded again from its own base face, and it is written after confirming that it overlaps (`recheck_failures`).
3. The forests that contain a new path are removed from the ZDD (the same as UnfoldingFilter of Counting), and the exact number of the rest is counted.

It stops in one of 3 cases.

- When the remaining number becomes 0 (`stop: none-left`).
- When a sampled forest has no overlapping pair at all (`nonoverlapping-forest`). That forest is written to `nonoverlapping.json`.
- When the limit on the number of rounds is reached.

In each round, the remaining number, the number of ZDD nodes, the time and the memory are written to `log.jsonl` (not included in this repository; regenerate it by running `survivor_loop`).

- The ZDD of spanning trees (SpanningTree), the filter used for the removal (UnfoldingFilter) and TdZdd are included from the sources of CountingNonoverlappingUnfoldings and compiled into this binary (the sources are not modified; the build products are placed in `build/` of this repository).
- At startup it is checked that edge i of the TdZdd graph is the same edge as line i of `polyhedron.grh`.
- The unfolding and the overlap test use the same code as `mope_search` (`cpp/common/unfold.hpp`).

When a nonoverlapping forest appears, it is also checked with a different implementation by `python -m durer.verify_forest`.

- It checks exactly that the cut edges form a rim-rooted forest and that the glued edges form a spanning tree of the faces.
- It unfolds the 137 faces by hinge rotations in 3 dimensions (decimal), and tests all 9180 pairs.
- A vertex that belongs to every face of the path in the tree has the same image in both triangles. The value obtained by testing that vertex against a line through that image is treated as exactly 0 (the same treatment as inheriting the image unchanged in C++).

### A path is already an "enclosed set" condition

The path P in the tree of an overlapping pair (A, B), together with a short connection joining A and B (crossing the shared edge, or going around the shared vertex v), forms a closed curve. Let W be the set of the vertices inside it.

- P is a simple path, so it crosses each edge at most once, and an edge that it crosses has one endpoint inside and the other outside. So P crosses only edges on the boundary of W, and crosses no edge inside W.
- Therefore the MOPE line "all edges of P are glued" already contains all forests "with the same W, whatever the shape of the tree inside W".

(On 2026-11-28, an "enclosed subtree condition", which also puts requirements on the edges inside W, was tried as `--clauses`. It does not remove forests by mistake, but it is less effective than paths, so it is not used.)

Thousands of paths joining the same pair are needed because W itself differs from forest to forest. The first-order formula of the next section gathers these together.

## 10. The first-order formula and the case split at heavy vertices (`durer.firstorder`, `--branch-filters`)

### The first-order formula

Suppose that the faces A and B share only the interior vertex v. Let X be the arc from A to B on the side that does not contain the parent edge of v (the cut edge toward the rim), and let W be the vertices of the subtrees that hang from v through the edges of X. The image of v of B unfolded along the path in the tree is displaced from the image of B placed by going around v, by the holonomy of the curve that encloses W. When the squeeze is strong, this displacement can be written with a first-order formula.

    d(W) = σ Σ_{u∈W} δ_u J(v − u)

- J(x, y) = (−y, x). Positions are the coordinates in the plan, and δ_u is the angle deficit of u.
- σ is +1 if the parent edge of v is on the counterclockwise arc from A to B, and −1 otherwise.
- A and B overlap near v exactly when d(W) is inside the open cone spanned by "the wedge of A and the reversed wedge of B".

Results checked at s = 2^-128 (1280 bits; decimal with 400 to 600 digits); all are numerical:

- `python -m durer.firstorder check`: for 200 recorded paths, the relative error between the predicted displacement and the displacement of the actual unfolding is within 2^-200 (`output/template/firstorder_check_K128.json`).
- `python -m durer.firstorder cone-check`: for 2 uniformly random forests, in all 1595 pairs that share a vertex, the cone test agreed with the actual overlap. The rule for σ agreed in 1873 pairs of 3 other forests.

Pairs that share an edge (741 paths have this form) are not yet handled by this formula.

### The case split at heavy vertices

Order the contributions c_u = σ δ_u J(v − u) of the vertices of W by decreasing size, as u_1, u_2, …. Consider a case in which, for some u_1…u_j, it is decided whether each of them is in W or not. Then compute the sum D of the contributions of the vertices that are in, and let R be the sum of |c_u| over the remaining vertices.

- If D is inside the cone, deeper than R × (1 + 2^-64), then there is an overlap whatever the rest is ("overlap").
- If D is outside the cone, away from it by the same amount, then there is no overlap ("no_overlap").
- Otherwise, the case is split in two according to whether the next vertex u_{j+1} is in or not.

`python -m durer.firstorder split-tree --depth 16` builds this binary tree to depth 16 for 924 pairs × both sides, and writes out the "overlap" leaves (`output/template/split_K128_d16.jsonl`). The pattern of a leaf is written out in full, including the trailing "not in" entries. R is computed excluding those vertices, so the trailing 0s are also part of the condition of the case. (`output/template/split_K128_d16.jsonl` is not included in this repository; regenerate it with the command above.)

(Correction, 2026-11-28: the `split_K128_d16.jsonl` of an earlier commit of the private working repository was written out with the trailing 0s dropped. As a result, a case decided by "V is in and r is not in" was applied as the condition "V is in" only. This was found because, in a check on forests sampled from the whole set of forests, 9 of 925 did not overlap, and all the misses were forests with r ∈ W for pairs at vertices 19 and 20. With the corrected list too, together with the seed paths, the remaining number became 0. When the check was redone with the corrected list, of the 1022 filters, the 183 for which forests actually existed gave 915 forests; all of these overlapped, and the decisions of the filters all agreed.)

- At depth 8 there are 10,809 overlap leaves, 12,060 no_overlap leaves, and 4852 undecided leaves.
- At depth 16 they are 27,585, 29,886 and 3198, respectively.

Only the top few weights (V and the vertices around it) are heavier by orders of magnitude, and the rest decrease gently. Therefore the number of undecided leaves does not decrease much when the depth is increased.

`survivor_loop --branch-filters FILE` removes from the ZDD, for each overlap leaf, the forests of that case (`cpp/survivor_loop/src/branch_filter.hpp`).

- The condition of a filter is "the parent edge of v is outside X, and whether each tracked vertex u_i hangs from the side of X is as in the pattern".
- The state is only: for each frontier vertex, its component number and, if it is in the component of v, the side of the branch it is on; and marks for each component (whether it contains the rim, whether it contains a tracked vertex, and, if it is the component of v, the side of that branch).
- There are at most 16 tracked vertices, and the same FrontierManager as SpanningTree is used.

With `--validate-filters N --validate-every M`, for one filter in every M, before the filter is applied, N forests are sampled from the ZDD in which only the forests of that case are kept, and the following 2 things are checked (`branch_log.jsonl`, and `branch_check_*` of `summary.json`; `branch_log.jsonl` is not included in this repository; regenerate it with the command above).

- Whether the pair really overlaps (tested by unfolding).
- Whether the decision of the filter agrees with the W computed directly from the forest (a check of the filter itself).

When the check is done while the filters are being applied, as the ZDD becomes smaller it happens more often that no forest of the case remains. So with `--validate-base` the forests are sampled from the ZDD before the filters are applied. `--validate-only` does only the check and does not apply the filters (about 0.5 seconds per filter, against the whole set of rim-rooted forests).

Applying the 1813 filters of depth 8 (first version) to the whole set of rim-rooted forests removes 58% of the forests. Moreover, this does not disagree with the fraction obtained by counting the condition directly on random forests.

This method decides which cases of forests to remove by an argument based on the first-order formula and an upper bound on the error. The check before the removal is also numerical, on sampled forests. So the results are treated as "numerical only".

### The margin of the decision and the error of the first-order formula

For each overlap leaf, the margin of the decision `slack_log2` = log2((depth of D inside the cone − R) / |D|) is written. For the original template (s = 2^-128), the minimum was −48.3 and the median −3.3. The error (relative) of the first-order formula, measured on the same 200 paths, is 2^(−28.4 − 2K), and becomes smaller in proportion to s². So for K ≳ 10 the margin exceeds the error, and in the range of Barish's statement (K ≥ 32768) it is safe enough. The detailed numbers and the application to the 4 cells of the solid are in [solid.md](solid.md).

## 11. How to read an incomplete search

When a limit is put on the length (`--max-len`) or on the number of nodes (`--max-nodes`), the search is not complete (`complete` of `search.json` is false). Even so, every recorded path certainly overlaps, so every forest that contains one certainly overlaps. Therefore the remaining number is an upper bound on the number of nonoverlapping nets (`meaning` of `count.json`).

To show that the number is 0, not all overlapping paths are needed. It is enough to have paths that certainly overlap and that remove all the forests.
