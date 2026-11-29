# Why the overlaps occur

Why does the template overlap when it is cut along a rim-rooted forest and unfolded? We set up a mechanism in the first-order approximation and compared it with multiprecision unfoldings (`python -m durer.mechanism`). Every number written here comes from numerical computation with Python's decimal, not from interval arithmetic.

## 1. The mechanism

Consider a vertex v of the cap cut along a forest, and two faces A and B that contain v.

- Let T be the union of the subtrees that hang beyond the child edges of v lying between A and B (on the side that does not contain the parent edge of v).
- In the unfolding, A and B are connected by a path that goes all the way around T. So B is placed at the position obtained from its position when the faces are laid flat around v by rotating it, by the sum κ_T of the angle deficits of T, about the centroid c_T of the angle deficits of T (the direction of the rotation is that of the rotation for a counterclockwise path).
- κ_T is small, in proportion to s², so near v the copy of B is translated by approximately `−κ_T J(v − c_T)` (J is the rotation by 90°).
- A and B are two wedges that touch only at v, so they overlap only when the direction of this translation falls inside the cone spanned by the directions of A and the "reversed directions of B". If T is empty (if A and B are in the same sector), the two faces stay apart inside the flat fan and do not overlap.

When A and B are on the two sides of a cut edge e = (a, b) (b is the end farther from the rim), T is the subtree S beyond b, and the test becomes the following.

> They overlap only when (c_S − b)·(b − a) < 0, that is, when the centroid of the subtree is on the a side of the line through b perpendicular to e.

If S is a single leaf, then c_S = b, and the cut only opens a gap with apex b, of the size of the angle deficit. If the centroid is beyond b, a gap opens. If the centroid has come back to the near side of b, the copy of e digs into the opposite face near b.

## 2. Comparison (s = 2^-64, 560 digits)

Uniformly random forests (Wilson's algorithm) were unfolded, and the real overlaps were compared with the prediction.

- The two sides of a cut: for the 27,200 cuts of 400 forests, the prediction and the actual result agreed in every case (7,865 overlapping, 19,335 not overlapping). `output/mechanism/edge_test_K64.json`
- All pairs: for 30 forests, all pairs of the 137 faces were examined. `output/mechanism/all_pairs_K64.json`
  - 5,890 pairs overlapped: 595 pairs sharing an edge, 5,295 pairs sharing only a vertex, and 0 pairs sharing nothing. When the cap is nearly flat, only faces that touch each other overlap.
  - The pairs sharing only a vertex agreed with the prediction of the mechanism above in every case: 5,295 overlapping pairs, 13,958 non-overlapping pairs, and 8,467 pairs in the same sector (none of them overlapping).
- The overlaps of pairs sharing only a vertex concentrate at vertices of large degree, such as V, lower_F_s, upper_F_s, r, lower_s and upper_s.

## 3. The role of the squeeze

The error of the first-order approximation is of order s⁴, and the prediction fails when the second-order term matters. For the test on the two sides of a cut, the misses were as follows (400 forests, 27,200 cuts).

| s | Misses |
|---|---|
| 2^-64 | 0 |
| 2^-16 | 249 (all "predicted to overlap but does not overlap") |
| 1 | 1,635 (both directions) |

This is consistent with the facts that a non-overlapping forest was found at s = 1 ([search.md](search.md), Section 9), that this forest also overlaps from s = 2^-8 on, and that Barish's statement is only about small s.

## 4. The hierarchy of curvature and "the dominant vertex"

Of the angle deficits at s = 1 (all proportional to s²), r accounts for 95% of the total (2^-28.1) and V for 5% (2^-32.4). The others are smaller by orders of magnitude, from 2^-39 for lower_s down to 2^-323 for the tips of the pockets. The positions are nested as well.

- Within 2^-24 of r there are upper_s, lower_s and the G and H groups.
- The F group is at 2^-9 from r, and the outer group is at 2^-9.7 from V.
- The pockets are at distances 2^-20 to 2^-115 from their parents.

Therefore the centroid c_S almost coincides with the position of the dominant vertex u of the subtree (the one for which angle deficit × distance from b is largest). The rule "it overlaps if u is on the near side of b" agreed for 27,018 of the 27,200 cuts (99.3%). The first-ranked term is, in the median, 2^29 times the second-ranked term, and the rule fails only when the first and the second are close. The dominant vertices at the overlapping cuts were, in decreasing order of frequency, V, lower_F_v, lower_s, upper_F_v, upper_G_s and r.

## 5. How to read this

To avoid an overlap, at every cut the centroid of the curvature hanging beyond it must lie further ahead. At every vertex, the combined motion of the child subtrees must be in a direction that does not push into the neighboring wedge. Almost all the curvature is concentrated at r and V, and the rest is placed, nested, over many levels of scale, so this condition becomes a lexicographic, combinatorial condition on "which side the heaviest one is on". The template can be read as built so that a forest going from the rim toward r and V always breaks this condition somewhere.

Removing even one pocket makes a non-overlapping forest appear ([variants.md](variants.md)). We think this is because the pockets, each at its own place, block the escape routes that "go ahead". However, which pocket blocks which escape route has not been examined yet.
