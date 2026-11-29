# Fewer vertices: variants of the template

The number of vertices of Barish's solid is 4 + 4 × (the number of interior vertices of the template), so removing one interior vertex of the template removes 4 vertices of the solid. There is little room to reduce on the side of the solid. The template is attached to all 4 faces of the tetrahedron because of the counting argument. If all four split into 2 or more pieces, then 8 or more pieces would have to be joined by the 6 edges of the tetrahedron, which is impossible, so some one of them is connected by its own edges alone. If one face is left flat, 3 × 2 + 1 = 7 pieces can be joined into a tree by the 6 edges, so this argument cannot be used. So we examine whether the vertices of the template can be reduced (`python -m durer.variants`).

## 1. How the variants are made

The template is a stacked triangulation, so removing a row together with all the rows stacked on the triangles of that row gives a stacked triangulation again (the faces are rebuilt by stacking the remaining rows). The stacking tree has the following shape.

- Under r (row 3) there are the branch of the upper side (rows 4–10) and the branch of the V side (rows 11–22).
- Each of the 8 anchors whose names end in `_y`, `_y0` or `_y1` (6, 9, 10, 13, 16, 18, 21, 22) carries two pockets (a pocket is 3 rows stacked in a single line). There are 16 pockets (their roots are 23, 26, …, 68), and the leaves of the tree are the 16 tip rows of the pockets (25, 28, …, 70).

The candidates are the following 40.

- `leaf_<r>`: the single tip row of a pocket (70 rows remain; 16 ways)
- `pocket_<r>`: the 3 rows of a whole pocket (68 rows; 16 ways)
- `anchor_<r>`: the 7 rows of a "y" anchor and its two pockets (64 rows; 8 ways)

With `--custom NAME=r1,r2,...` any combination can also be made (the rows stacked on them are added automatically). The data of a variant are in `data/variants/<name>/` (generated), and the result is in `output/variants/<name>/result.json`.

## 2. Checks for each variant

1. Exact (integers): the same checks as in Section 4 of [template.md](template.md). They look at whether it is a stacked triangulation, the tiling, the heights, strict convexity for every s, and the upper bound on the slope. The number of rim-rooted forests is also counted, by the matrix-tree theorem.
2. Numerical screen (the default is s = 2^-128, 1280 bits):
   1. Collect the overlapping paths of at most 10 faces with `mope_search` and use them as seeds.
   2. With `survivor_loop`, sample 5 of the remaining forests per round and run 300 rounds (1500 forests in total).
   3. If a non-overlapping forest appears, the variant has lost the property (that part is needed). The forest is checked with `verify_forest` (a separate implementation in Python) at both s = 2^-128 and 2^-256.
   4. If none appears, the variant "passed the screen". This is not a proof, because it may only be that non-overlapping forests are few.

For the original template, no non-overlapping forest has appeared even after sampling more than 6000 forests at the same s ([search.md](search.md), Section 9).

## 3. Removing any single interior vertex (`vertex_<r>`)

For a convex cap, the way the faces are spanned is determined by the lower convex hull of the lifted points (x, y, −h). So when one vertex v is removed, only the hole around v changes, and the hole is spanned again by those triangles on the vertices adjacent to v for which all the remaining points are above (or on) the plane of the triangle (`template.remove_vertex_hull`). The template obtained in this way is in general not a stacked triangulation.

- The edge numbers are kept in the original stacking order. The new edges are inserted at the position where the first edge of v was. The ZDD frontier is at most 16.
- After the hole is spanned again, the tiling (the sum of the areas) and strict convexity are checked with integers, so a wrong spanning would fail there.
- When a leaf (the tip of a pocket) is removed, the result agrees with the faces rebuilt by stacking (checked).

## 4. Removing by the first-order case split first, then sampling

The variants that were not decided by the screens of 1500–5000 forests were decided by the following procedure. All of it is at s = 2^-128, 1280 bits.

1. Compute the angle deficits around the vertices of the variant with `mope_search --check-fans`.
2. With `python -m durer.firstorder split-tree --template-json data/variants/<name>/template.json --fans <fans.json> --depth 16`, build the first-order case split for the pairs that share a vertex (the list of the cases decided as "always overlaps").
3. Use the overlapping paths of `mope_search --max-len 12` as seeds and remove them from the ZDD together with the case split (`survivor_loop --branch-filters`).
4. Sample 5 forests at a time from the remaining forests, and keep adding paths.

The first-order case split removes the "always overlaps" forests in bulk, so what remains is a set in which non-overlapping forests are more likely to be mixed, and a non-overlapping forest, if there is one, is found quickly. On the controls for which a non-overlapping forest was already known (pocket 53, tip 40), this procedure also found a non-overlapping forest, at the 2nd forest in each. The forests found are checked, as in the screen, with the separate implementation in Python at both s = 2^-128 and 2^-256.

## 5. Results (s = 2^-128, 1280 bits, numerical)

Every variant was still strictly convex after the removal (exact). "Needed" means that a non-overlapping forest was found, and that the separate implementation in Python also confirmed that it does not overlap at both s = 2^-128 and 2^-256.

| Removed | Vertices | Result |
|---|---|---|
| An anchor and its two pockets (8 ways) | 64 | all 8 needed |
| A whole pocket (16 ways) | 68 | all 16 needed (pocket 32 was found at the 2106th forest, 62 at the 1794th) |
| One tip vertex of a pocket (16 ways) | 70 | all 16 needed (the slowest were 34 at the 7879th forest, 40 at the 11,971st, 64 at the 5085th) |
| Two or three of the tips 34, 40, 64 | 69, 68 | all 4 needed |
| Any one interior vertex, removed by the convex hull (52 ways, excluding the leaves) | 70 | all 52 needed: 27 by the screen of 1500 forests, 14 by 5000 forests, and the remaining 11 were found at the 1st–14th forest by the procedure of Section 4 (9, 32, 35 were also found by a screen of 20,000 forests, at the 7802nd, 8066th and 5080th forest) |
| Pockets 32 and 62 | 65 | needed |
| 8 tips (34, 40, 43, 46, 61, 64, 67, 70) | 63 | needed |
| Pockets 32, 62 and 6 tips | 59 | needed |

In summary, whichever one of the 68 interior vertices of the template (16 leaves and the 52 others) is removed, there is a forest that unfolds without overlap. With the points of the current template where they are, not even one vertex can be removed. To make the solid smaller, the positions of the points have to be made anew (a clue for that is in [mechanism.md](mechanism.md)).

Result files: `output/variants/<name>/result.json` (screen); `output/variants/<name>/firstorder_K128/loop12/summary.json`, `nonoverlapping_verify_K128.json` and `nonoverlapping_verify_K256.json` (the procedure of Section 4).
