# Readable coordinates: writing the template by a table of rules

Barish's template (71 vertices) has its coordinates given as 168-bit numbers, and cannot be read as it is. Here we rewrite a cap with the same triangulation in the form "each vertex is placed by a short rule from vertices placed earlier". The tool is `python -m durer.axis`. Only the table of coordinates was used.

The results first.

- The coordinates of the template can be rebuilt from 68 rules and the "height rule" without a single bit of difference (exact).
- By rounding the numbers of the rules, we built a cap in which **121 of the 136 numbers are a single power of 2, and the rest are sums of 2 or 3** (`output/small/simple/rules.json`). The set of faces and the edge numbers are the same as the template's.
- For this cap, all rooted forests overlap in the first-order model (`fo_zdd`, sign decisions at MPFR 512 bits). The 1000 clauses used (440 leaves, 560 seeds) pass the interval arithmetic of `durer.certify` for every s with 0 < s ≤ 2^-128 (they pass up to 2^-80), and the ZDD of `durer.cover` left 0 forests.
- We also built the solid made by gluing 4 copies of this cap (276 vertices, 548 faces) (section 7). We checked that it is strictly convex and that the clauses pass in all 4 cells.
- The same cap can also be written more briefly as "a frame of 8 vertices and 8 detectors" (section 6, `python -m durer.gadget`). This one was also checked as far as the solid.
- In the cap with coarser exponents of the parts (section 8), the detectors became larger, and the range in which the clauses pass in the 4 cells of the solid widened to 0 < s ≤ 2^-40.

## 1. Form of the rules

An interior vertex k (rows 3 to 70) is placed, in the stacking order, inside the triangle of 3 vertices placed earlier. Its position is given in one of the following two ways.

- **Barycentric**: `P_k = P_A + λ_B (P_B − P_A) + λ_C (P_C − P_A)`. A, B, C are the 3 corners of the triangle in which it is placed.
- **Axis**: `P_k = P_A + a·u + b·Ju`, `u = P_T − P_A`, `J(x, y) = (−y, x)`. A is a vertex placed earlier, and T is the vertex toward which the axis points.

The height is set by what fraction of "the upper bound that keeps the cap convex" the prominence is.

- `h_k = (height at P_k of the roof before k is placed) + ρ_k · tmax_k`.
- tmax_k is the upper bound of the prominence for which convexity is kept at every one of the 3 edges of the triangle in which k is placed (the condition that the vertex beyond the edge lies below the plane of the new face; it is determined exactly in rational numbers).
- The first vertex r has `h_r = 1`. The 3 corners of the rim have height 0.

The cap itself is `(x, y, −s·h / 2^16)`, following the convention of [template.md](template.md).

## 2. What was read from the template

Rewriting the coordinates of the template by the rules above (`python -m durer.axis show`) showed the following. The numbers were computed from the exact values.

- Rebuilding: if the numbers of the rules are used without rounding, the coordinates and heights of the 71 vertices agree completely with the template.
- Heights: ρ is 1/2 for 65 vertices, that is, all except r (vertex height 1), upper_s (1/26) and V (13/50) (the difference from 1/2 is at most 2^-35). The heights are 296-bit numbers, but their content was a single rule: "half of the upper bound".
- The second vertex k of a pocket (16 of them): with the first vertex j of the pocket as the origin and the apex T of the pocket as the axis, we have `b = ±2^-β` and `a ≈ b²/2` (the deviation is within a few %) (β is 21 to 69). This is a placement in which j and k are nearly equidistant from T and both base angles are less than 90°. Written in barycentric coordinates, this relation cannot be seen.
- The third vertex m of a pocket (16 of them): the midpoint of j and k, moved toward the third corner by 2^-c.
- The `_y` vertices (8 of them) and j (16 of them): the barycentric coordinates are powers of 2 of the form (ε², ε) (for example 2^-64 and 2^-32).
- Only the 15 numbers of the following 9 vertices are not powers of 2 (the frame vertices r, V, upper_s, upper_F_s, upper_F_v, lower_s, lower_F_s, lower_F_v, and the sealing vertex lower_H_s; in the rest of this section and in section 3, these 9 vertices are called "the frame"). They are placed by direction and distance as seen from r; for example, upper_s and lower_s are at the same distance from r (2^-23 times |X − r|).

As seen in [small.md](small.md), rounding a single number to 20 bits while keeping the barycentric coordinates breaks the property. If k is written by "the axis from j toward T", the isosceles relation is kept even when the frame is moved, so the numbers of the frame can be rounded coarsely.

## 3. The simplified cap

The numbers were simplified in the following order, and each time the result was checked in the first-order model (`fo_zdd`).

1. Round all the rules of the pockets and of `_y` to a single power of 2, and ρ to 1/2 (the frame is left as it is): 0 forests remain.
2. Round the 15 numbers of the frame to the same number of significant bits: at 5 bits, 0 forests remain. At 4 bits or fewer, forests that do not overlap appear.
3. Make the ρ of upper_s and of V powers of 2: with (1/16, 1/4) and with (1/32, 1/4), 0 forests remain. If either one is set to 1/2, forests that do not overlap appear.

What we adopted is "frame at 5 bits; ρ is 1/16 for upper_s, 1/4 for V, and 1/2 for the others".

- Of the 136 position numbers, 121 are a single power of 2, 8 are a sum or difference of two, and 7 of three. The smallest exponent is 2^-139.
- r is (7/32, 7/16).

### Table of rules

X = (0, 0), U = (1, 0), Y = (0, 1). Numbers are written like `2^−27 − 2^−30`.

| Row | Name | Triangle it is placed in | Position | ρ |
|---|---|---|---|---|
| 3 | r | X, U, Y | X + (2^−2 − 2^−5)·(U − X) + (2^−1 − 2^−4)·(Y − X) | 1 |
| 4 | upper_s | X, U, r | r + (2^−27 − 2^−30 − 2^−32)·(X − r) + (2^−24 + 2^−27)·(U − r) | 1/16 |
| 5 | upper_G_s | U, r, upper_s | upper_s + (2^−31)·(U − upper_s) + (2^−40)·(r − upper_s) | 1/2 |
| 6 | upper_G_y | U, upper_G_s, upper_s | upper_G_s + (2^−64)·(U − upper_G_s) + (2^−32)·(upper_s − upper_G_s) | 1/2 |
| 7 | upper_F_s | X, U, upper_s | upper_s + (2^−8)·(X − upper_s) + (2^−13 + 2^−15 − 2^−17)·(U − upper_s) | 1/2 |
| 8 | upper_F_v | X, U, upper_F_s | upper_F_s + (2^−18 + 2^−20 − 2^−22)·(X − upper_F_s) + (2^−18 + 2^−21)·(U − upper_F_s) | 1/2 |
| 9 | upper_F_y1 | X, upper_F_v, upper_F_s | upper_F_s + (2^−20)·(X − upper_F_s) + (2^−10)·(upper_F_v − upper_F_s) | 1/2 |
| 10 | upper_F_y0 | U, upper_F_s, upper_F_v | upper_F_s + (2^−20)·(U − upper_F_s) + (2^−10)·(upper_F_v − upper_F_s) | 1/2 |
| 11 | V | U, Y, r | r + (2^−3 − 2^−6)·(U − r) + (2^−3 + 2^−7)·(Y − r) | 1/4 |
| 12 | outer_s | U, Y, V | V + (2^−20)·(U − V) + (2^−9)·(Y − V) | 1/2 |
| 13 | outer_y | Y, V, outer_s | outer_s + (2^−18)·(Y − outer_s) + (2^−9)·(V − outer_s) | 1/2 |
| 14 | lower_s | Y, r, V | r + (2^−27 − 2^−29 − 2^−31)·(Y − r) + (2^−20)·(V − r) | 1/2 |
| 15 | lower_H_s | Y, r, lower_s | lower_s + (2^−25 + 2^−27 − 2^−29)·(Y − lower_s) + (2^−53)·(r − lower_s) | 1/2 |
| 16 | lower_H_y | Y, r, lower_H_s | lower_H_s + (2^−50)·(Y − lower_H_s) + (2^−25)·(r − lower_H_s) | 1/2 |
| 17 | lower_G_s | r, V, lower_s | lower_s + (2^−42)·(r − lower_s) + (2^−30)·(V − lower_s) | 1/2 |
| 18 | lower_G_y | V, lower_s, lower_G_s | lower_G_s + (2^−62)·(V − lower_G_s) + (2^−31)·(lower_s − lower_G_s) | 1/2 |
| 19 | lower_F_s | Y, lower_s, V | lower_s + (2^−8 − 2^−10 + 2^−12)·(Y − lower_s) + (2^−9 + 2^−12)·(V − lower_s) | 1/2 |
| 20 | lower_F_v | Y, lower_F_s, V | lower_F_s + (2^−17 − 2^−20 − 2^−22)·(Y − lower_F_s) + (2^−17 − 2^−22)·(V − lower_F_s) | 1/2 |
| 21 | lower_F_y1 | Y, lower_F_s, lower_F_v | lower_F_s + (2^−20)·(Y − lower_F_s) + (2^−10)·(lower_F_v − lower_F_s) | 1/2 |
| 22 | lower_F_y0 | V, lower_F_v, lower_F_s | lower_F_s + (2^−20)·(V − lower_F_s) + (2^−10)·(lower_F_v − lower_F_s) | 1/2 |
| 23 | upper_G_gsj | upper_s, upper_G_y, upper_G_s | upper_G_y + (2^−68)·(upper_s − upper_G_y) + (2^−34)·(upper_G_s − upper_G_y) | 1/2 |
| 24 | upper_G_gsk | upper_s, upper_G_gsj, upper_G_s | upper_G_gsj + (2^−101)·u + (2^−50)·Ju, u = upper_G_s − upper_G_gsj | 1/2 |
| 25 | upper_G_gsm | upper_s, upper_G_gsj, upper_G_gsk | upper_G_gsk + (2^−136)·(upper_s − upper_G_gsk) + (2^−1)·(upper_G_gsj − upper_G_gsk) | 1/2 |
| 26 | upper_G_gPj | U, upper_G_y, upper_s | upper_G_y + (2^−34)·(U − upper_G_y) + (2^−68)·(upper_s − upper_G_y) | 1/2 |
| 27 | upper_G_gPk | U, upper_G_gPj, upper_s | upper_G_gPj + (2^−139)·u + (−2^−69)·Ju, u = U − upper_G_gPj | 1/2 |
| 28 | upper_G_gPm | upper_s, upper_G_gPk, upper_G_gPj | upper_G_gPk + (2^−110)·(upper_s − upper_G_gPk) + (2^−1)·(upper_G_gPj − upper_G_gPk) | 1/2 |
| 29 | upper_F_p11j | X, upper_F_y1, upper_F_s | upper_F_y1 + (2^−20)·(X − upper_F_y1) + (2^−40)·(upper_F_s − upper_F_y1) | 1/2 |
| 30 | upper_F_p11k | X, upper_F_p11j, upper_F_s | upper_F_p11j + (2^−83)·u + (−2^−41)·Ju, u = X − upper_F_p11j | 1/2 |
| 31 | upper_F_p11m | upper_F_s, upper_F_p11k, upper_F_p11j | upper_F_p11j + (2^−66)·(upper_F_s − upper_F_p11j) + (2^−1)·(upper_F_p11k − upper_F_p11j) | 1/2 |
| 32 | upper_F_p10j | upper_F_s, upper_F_y1, upper_F_v | upper_F_y1 + (2^−40)·(upper_F_s − upper_F_y1) + (2^−20)·(upper_F_v − upper_F_y1) | 1/2 |
| 33 | upper_F_p10k | upper_F_s, upper_F_p10j, upper_F_v | upper_F_p10j + (2^−83)·u + (2^−41)·Ju, u = upper_F_v − upper_F_p10j | 1/2 |
| 34 | upper_F_p10m | upper_F_s, upper_F_p10j, upper_F_p10k | upper_F_p10k + (2^−80)·(upper_F_s − upper_F_p10k) + (2^−1)·(upper_F_p10j − upper_F_p10k) | 1/2 |
| 35 | upper_F_p01j | upper_F_s, upper_F_v, upper_F_y0 | upper_F_y0 + (2^−40)·(upper_F_s − upper_F_y0) + (2^−20)·(upper_F_v − upper_F_y0) | 1/2 |
| 36 | upper_F_p01k | upper_F_s, upper_F_v, upper_F_p01j | upper_F_p01j + (2^−83)·u + (−2^−41)·Ju, u = upper_F_v − upper_F_p01j | 1/2 |
| 37 | upper_F_p01m | upper_F_s, upper_F_p01k, upper_F_p01j | upper_F_p01j + (2^−82)·(upper_F_s − upper_F_p01j) + (2^−1)·(upper_F_p01k − upper_F_p01j) | 1/2 |
| 38 | upper_F_p00j | U, upper_F_s, upper_F_y0 | upper_F_y0 + (2^−20)·(U − upper_F_y0) + (2^−40)·(upper_F_s − upper_F_y0) | 1/2 |
| 39 | upper_F_p00k | U, upper_F_s, upper_F_p00j | upper_F_p00j + (2^−83)·u + (2^−41)·Ju, u = U − upper_F_p00j | 1/2 |
| 40 | upper_F_p00m | upper_F_s, upper_F_p00j, upper_F_p00k | upper_F_p00k + (2^−66)·(upper_F_s − upper_F_p00k) + (2^−1)·(upper_F_p00j − upper_F_p00k) | 1/2 |
| 41 | outer_gsj | V, outer_s, outer_y | outer_y + (2^−40)·(V − outer_y) + (2^−20)·(outer_s − outer_y) | 1/2 |
| 42 | outer_gsk | V, outer_s, outer_gsj | outer_gsj + (2^−43)·u + (−2^−21)·Ju, u = outer_s − outer_gsj | 1/2 |
| 43 | outer_gsm | V, outer_gsk, outer_gsj | outer_gsj + (2^−63)·(V − outer_gsj) + (2^−1)·(outer_gsk − outer_gsj) | 1/2 |
| 44 | outer_gPj | Y, V, outer_y | outer_y + (2^−20)·(Y − outer_y) + (2^−40)·(V − outer_y) | 1/2 |
| 45 | outer_gPk | Y, V, outer_gPj | outer_gPj + (2^−43)·u + (2^−21)·Ju, u = Y − outer_gPj | 1/2 |
| 46 | outer_gPm | V, outer_gPj, outer_gPk | outer_gPj + (2^−36)·(V − outer_gPj) + (2^−1)·(outer_gPk − outer_gPj) | 1/2 |
| 47 | lower_H_gsj | r, lower_H_s, lower_H_y | lower_H_y + (2^−54)·(r − lower_H_y) + (2^−27)·(lower_H_s − lower_H_y) | 1/2 |
| 48 | lower_H_gsk | r, lower_H_s, lower_H_gsj | lower_H_gsj + (2^−71)·u + (−2^−35)·Ju, u = lower_H_s − lower_H_gsj | 1/2 |
| 49 | lower_H_gsm | r, lower_H_gsk, lower_H_gsj | lower_H_gsk + (2^−98)·(r − lower_H_gsk) + (2^−1)·(lower_H_gsj − lower_H_gsk) | 1/2 |
| 50 | lower_H_gQj | Y, r, lower_H_y | lower_H_y + (2^−27)·(Y − lower_H_y) + (2^−54)·(r − lower_H_y) | 1/2 |
| 51 | lower_H_gQk | Y, r, lower_H_gQj | lower_H_gQj + (2^−71)·u + (2^−35)·Ju, u = Y − lower_H_gQj | 1/2 |
| 52 | lower_H_gQm | r, lower_H_gQj, lower_H_gQk | lower_H_gQj + (2^−48)·(r − lower_H_gQj) + (2^−1)·(lower_H_gQk − lower_H_gQj) | 1/2 |
| 53 | lower_G_gsj | lower_s, lower_G_s, lower_G_y | lower_G_y + (2^−66)·(lower_s − lower_G_y) + (2^−33)·(lower_G_s − lower_G_y) | 1/2 |
| 54 | lower_G_gsk | lower_s, lower_G_s, lower_G_gsj | lower_G_gsj + (2^−97)·u + (−2^−48)·Ju, u = lower_G_s − lower_G_gsj | 1/2 |
| 55 | lower_G_gsm | lower_s, lower_G_gsk, lower_G_gsj | lower_G_gsj + (2^−131)·(lower_s − lower_G_gsj) + (2^−1)·(lower_G_gsk − lower_G_gsj) | 1/2 |
| 56 | lower_G_gPj | V, lower_s, lower_G_y | lower_G_y + (2^−33)·(V − lower_G_y) + (2^−66)·(lower_s − lower_G_y) | 1/2 |
| 57 | lower_G_gPk | V, lower_s, lower_G_gPj | lower_G_gPj + (2^−135)·u + (2^−67)·Ju, u = V − lower_G_gPj | 1/2 |
| 58 | lower_G_gPm | lower_s, lower_G_gPj, lower_G_gPk | lower_G_gPk + (2^−107)·(lower_s − lower_G_gPk) + (2^−1)·(lower_G_gPj − lower_G_gPk) | 1/2 |
| 59 | lower_F_p11j | Y, lower_F_s, lower_F_y1 | lower_F_y1 + (2^−20)·(Y − lower_F_y1) + (2^−40)·(lower_F_s − lower_F_y1) | 1/2 |
| 60 | lower_F_p11k | Y, lower_F_s, lower_F_p11j | lower_F_p11j + (2^−83)·u + (2^−41)·Ju, u = Y − lower_F_p11j | 1/2 |
| 61 | lower_F_p11m | lower_F_s, lower_F_p11j, lower_F_p11k | lower_F_p11k + (2^−66)·(lower_F_s − lower_F_p11k) + (2^−1)·(lower_F_p11j − lower_F_p11k) | 1/2 |
| 62 | lower_F_p10j | lower_F_s, lower_F_v, lower_F_y1 | lower_F_y1 + (2^−40)·(lower_F_s − lower_F_y1) + (2^−20)·(lower_F_v − lower_F_y1) | 1/2 |
| 63 | lower_F_p10k | lower_F_s, lower_F_v, lower_F_p10j | lower_F_p10j + (2^−83)·u + (−2^−41)·Ju, u = lower_F_v − lower_F_p10j | 1/2 |
| 64 | lower_F_p10m | lower_F_s, lower_F_p10k, lower_F_p10j | lower_F_p10j + (2^−82)·(lower_F_s − lower_F_p10j) + (2^−1)·(lower_F_p10k − lower_F_p10j) | 1/2 |
| 65 | lower_F_p01j | lower_F_s, lower_F_y0, lower_F_v | lower_F_y0 + (2^−40)·(lower_F_s − lower_F_y0) + (2^−20)·(lower_F_v − lower_F_y0) | 1/2 |
| 66 | lower_F_p01k | lower_F_s, lower_F_p01j, lower_F_v | lower_F_p01j + (2^−83)·u + (2^−41)·Ju, u = lower_F_v − lower_F_p01j | 1/2 |
| 67 | lower_F_p01m | lower_F_s, lower_F_p01j, lower_F_p01k | lower_F_p01k + (2^−76)·(lower_F_s − lower_F_p01k) + (2^−1)·(lower_F_p01j − lower_F_p01k) | 1/2 |
| 68 | lower_F_p00j | V, lower_F_y0, lower_F_s | lower_F_y0 + (2^−20)·(V − lower_F_y0) + (2^−40)·(lower_F_s − lower_F_y0) | 1/2 |
| 69 | lower_F_p00k | V, lower_F_p00j, lower_F_s | lower_F_p00j + (2^−83)·u + (−2^−41)·Ju, u = V − lower_F_p00j | 1/2 |
| 70 | lower_F_p00m | lower_F_s, lower_F_p00k, lower_F_p00j | lower_F_p00j + (2^−66)·(lower_F_s − lower_F_p00j) + (2^−1)·(lower_F_p00k − lower_F_p00j) | 1/2 |

### Coordinate files

The plane coordinates computed by the rules have denominators up to 2^458. To match the scale of `template.json` (2^-168 in the plane, 2^-296 for the heights), each time a vertex is placed, its plane coordinates are rounded to a multiple of 2^-168 and its height to a multiple of 2^-296 (later vertices are computed from the rounded values). Barish's 168-bit coordinates are thought to be values rounded in the same way.

- `output/small/simple/rules.json`: the rules (exact, as fractions).
- `output/small/simple/cap71/cap/template.json`: the rounded coordinates. It has the same format as `data/template/template.json`, and `polyhedron.grh` is identical to that of the template.

## 4. Checks

`python -m durer.axis certify --rules output/small/simple/rules.json --out output/small/simple/cap71` does the following in order. The results are in `output/small/simple/cap71/summary.json`.

| Check | Method | Result |
|---|---|---|
| The faces are the same as the template's (as a set), and the edge numbers are the same | Comparison of integers | Same |
| Each vertex is in the interior of the triangle in which it is placed, and the cap is strictly convex | Exact computation in rational numbers | Passed |
| All rooted forests overlap (first-order model) | `fo_zdd`, sign decisions at MPFR 512 bits | 0 remain out of 4.5 × 10^41. 440 leaves, 560 seeds |
| Those clauses hold for every s with 0 < s ≤ 2^-128 | `durer.certify`, interval arithmetic (exact) | Leaves 440/440, seeds 560/560 |
| The clauses cover all rooted forests | `durer.cover`, ZDD (integers, exact) | 0 remain |

Other things that were checked.

- Range of s: the same clauses all pass with s₀ = 2^-80 as well (`certificate_K80.json`). At 2^-72, 1 leaf does not pass. These are the values for a single cap (in the untilted orientation) (the 4 cells of the solid were checked at 2^-128; section 7).
- Effect of the rounding: without rounding the plane coordinates (480 bits, the values of the rules themselves) and with the heights at 900 bits, 0 forests still remained in the first-order model. The property does not depend on how the rounding to 168 bits is done.
- We cannot say "proved". The stage is that the part checked by computer passes for this cap too (the lemmas of [proof.md](proof.md) have not yet been checked by a person).

## 5. What did not work

- Taking the frame to 4 bits or fewer: with uniform rounding, forests that do not overlap appear. The fine adjustment of coarsening the numbers one at a time has only been tried partway (setting r to (1/4, 7/16) did not pass when the others were at 5 bits).
- Setting every ρ to 1/2: it breaks if either upper_s or V is set to 1/2.
- Making the nesting shallower: even after multiplying the exponents of the rules uniformly by γ (0.875, 0.75, 0.5) and readjusting the pockets so that they fit in their triangles, forests that do not overlap appeared. The reason is that the relations between the scales are not determined by linear expressions in the exponents alone (for example, the gP pocket of upper_G fits inside a thin triangle whose width is "the 2^-40 of the rule of upper_G_s" × "the distance between upper_s and r" × a constant determined by the angle). To make the nesting shallower, the inequalities have to be written out pocket by pocket and the design redone. (Later, by coarsening the exponents one at a time starting from the writing by parts of section 6, the detectors could be made shallower. Section 8.)

## 6. Writing by parts

The table of section 3 gives a rule for each vertex, and has 136 numbers. Using the structure found in section 3 of [small.md](small.md) (frame and detectors), a cap with the same triangulation can be written with fewer numbers (`python -m durer.gadget`).

### Frame (8 vertices)

X = (0, 0), U = (1, 0), Y = (0, 1). As in section 1, the height is "ρ times the upper bound that keeps the cap convex". However, the order in which the vertices are placed differs from the row order of section 1. The 8 vertices of the frame are placed in the order of the table below, and then the detectors are placed in the order of their table (in the order S, y, the pocket of S, the pocket of T; inside a pocket, in the order j, k, m). ρ is the value for placing in this order; for some vertices, recounting in the row order gives a different value.

| Vertex | Position | ρ |
|---|---|---|
| r | (7/32, 7/16) | height 1 |
| upper_s | r + 2^-24 (U − r) + 2^-28 (X − r) | 1/16 |
| upper_F_s | upper_s + 2^-8 (X − upper_s) + 2^-13 (U − upper_s) | 1/2 |
| upper_F_v | upper_F_s + 2^-18 (X − upper_F_s) + 2^-18 (U − upper_F_s) | 1/2 |
| V | r + (1/16, 1/32) = (9/32, 15/32) | 1/4 |
| lower_s | r + 2^-20 (V − r) + 2^-28 (Y − r) | 1/2 |
| lower_F_s | lower_s + 2^-8 (Y − lower_s) + 2^-9 (V − lower_s) | 1/2 |
| lower_F_v | lower_F_s + 2^-17 (Y − lower_F_s) + 2^-17 (V − lower_F_s) | 1/2 |

The numbers of the frame are chosen so that the key angles are a little less than 90°. For example, seen from r, V is in a direction at 84.7° to Y. When only V was moved to the direction 21.8° from r (24.5° in the template), keeping the rest of the frame of the template, the angle between Y and V seen from lower_F_s went from 88.8° to 91.6°, and forests that do not overlap appeared.

### Detectors (8 of them)

One detector consists of 7 vertices: 1 anchor and 2 pockets. The top 4 in the table below create a new sealing vertex S, so they have 8 vertices. In total, 8 + 4 × 8 + 4 × 7 = 68 vertices.

A detector is determined by three vertices: the watched vertex v, the far vertex T, and the sealing vertex S. `_y` (the anchor) is placed in the face (T, S, v), and in front of it are placed one pocket with apex T and one pocket with apex S.

There are 2 ways to position the anchor.

- Just before S: `y = S + η (v − S) + η² (T − S)`. S is a vertex created for each detector, `S = v + α (T − v) + γ (w − v)` (w is the third corner of the face (v, T, w)).
- Right next to v: `y = v + ρ (S − v) + ρ² (T − v)`. S is a vertex of the frame (upper_F_v, lower_F_v).

| Detector | v | T | S | Numbers |
|---|---|---|---|---|
| upper_G | upper_s | U | created (w = r) | α = 2^-31, γ = 2^-40, η = 2^-32, f = 2^-34 |
| outer | V | Y | created (w = U) | α = 2^-9, γ = 2^-20, η = 2^-9, f = 2^-20 |
| lower_H | r | Y | created (w = lower_s) | α = 2^-25, γ = 1 − 2^-25 − 2^-53, η = 2^-25, f = 2^-27 |
| lower_G | lower_s | V | created (w = r) | α = 2^-30, γ = 2^-42, η = 2^-31, f = 2^-33 |
| upper_F (X side) | upper_F_s | X | upper_F_v | ρ = 2^-10, f = 2^-20 |
| upper_F (U side) | upper_F_s | U | upper_F_v | ρ = 2^-10, f = 2^-20 |
| lower_F (Y side) | lower_F_s | Y | lower_F_v | ρ = 2^-10, f = 2^-20 |
| lower_F (V side) | lower_F_s | V | lower_F_v | ρ = 2^-10, f = 2^-20 |

The 3 vertices of a pocket (apex Z, face (Z, y, v)) are placed by the same formulas in every detector. Let e = Z − y, let n be e rotated by 90° and pointed toward the side of v, and let b₀ = y + f e.

- `j = b₀ + δ n`, `k = b₀ + β n + x e`, `x = (β² − δ²) / (2 (1 − f))`. j and k become nearly equidistant from Z (the difference is of the order of the 4th power of β), and both base angles are less than 90°.
- β is the smaller of "half of the width that the face reaches in the direction of n" and f / 2^16; δ = β / 2^20.
- m is the midpoint of j and k, moved toward v until its component in the direction of e is x / 4. If it is moved beyond about x / 2, one of the angles m-j-Z and m-k-Z exceeds 90°, and the pocket stops working (x / 4 is a value chosen with some margin).

For the heights, ρ = 1/2 was used for all vertices of the detectors (1/256 also passes).

### Checks

`python -m durer.gadget certify` (`output/small/parts/cap71/`). As in section 4, the coordinates were rounded to 2^-168 and 2^-296 before checking.

| Check | Result |
|---|---|
| The faces are the same as the template's, and the edge numbers are the same (comparison of integers) | Same |
| Strictly convex (rational numbers, exact) | Passed |
| All rooted forests overlap (`fo_zdd`, first-order model) | 0 remain. 469 leaves, 567 seeds |
| The clauses hold for every s with 0 < s ≤ 2^-128 (`durer.certify`, interval arithmetic) | Leaves 469/469, seeds 567/567 |
| The clauses cover all rooted forests (`durer.cover`, ZDD) | 0 remain |

If only the 60 vertices of the detectors are placed by these formulas and the 8 vertices of the frame are left at their positions in the template, 0 forests remain as well (`python -m durer.gadget rebuild`, first-order model).

## 7. The solid

We built the solid obtained by gluing the simplified cap onto the 4 faces of the tetrahedron A = (0,0,0), B = (1,0,0), D = (0,1,0), C = (1,1,1), in the same way as for the template (`python -m durer.solid_of`; the gluing is the same as cellRow and cellIndex of [solid.md](solid.md)). 276 vertices, 548 faces.

| | Cap of the table of rules (`output/small/simple/solid/`) | Cap by parts (`output/small/parts/solid/`) |
|---|---|---|
| A closed surface, strictly convex at all 822 edges (integers, exact) | Passed | Passed |
| The cells touch each other only along the 6 edges of the tetrahedron (integers, exact) | Passed | Passed |
| In the 4 cells, the clauses hold for 0 < s ≤ 2^-128 (interval arithmetic) | Leaves 440/440, seeds 560/560 | Leaves 469/469, seeds 567/567 |

For the cap by parts, everything passes up to s₀ = 2^-80 even in the tilted cell (cell 1) (at 2^-72, 2 leaves fail).

Both are solids for which, if the lemmas of [proof.md](proof.md) are correct, one can say "it cannot be edge-unfolded for 0 < s ≤ 2^-128"; they have the same arrangement of faces and the same number of vertices as Barish's solid. The lemmas have not yet been checked; that is the same too.

## 8. A cap with shallower nesting

The exponents in the tables of section 6 (2^-31 and so on) were matched to the template. We searched for how coarse they can be made by making the exponents smaller one at a time and checking in the first-order model each time (`tools/small/descend.py`; a change is adopted only if the cap can be built and `fo_zdd` gives no forest that does not overlap). After 21 iterations, the numbers became the following (`output/small/shallow/exponents.json`).

| Vertex | Position | ρ |
|---|---|---|
| r | (7/32, 7/16) | height 1 |
| upper_s | r + 2^-21 (U − r) + 2^-25 (X − r) | 1/16 |
| upper_F_s | upper_s + 2^-7 (X − upper_s) + 2^-12 (U − upper_s) | 1/2 |
| upper_F_v | upper_F_s + 2^-4 (X − upper_F_s) + 2^-4 (U − upper_F_s) | 1/2 |
| V | r + (1/16, 1/32) = (9/32, 15/32) | 1/4 |
| lower_s | r + 2^-19 (V − r) + 2^-27 (Y − r) | 1/2 |
| lower_F_s | lower_s + 2^-8 (Y − lower_s) + 2^-9 (V − lower_s) | 1/2 |
| lower_F_v | lower_F_s + 2^-9 (Y − lower_F_s) + 2^-9 (V − lower_F_s) | 1/2 |

| Detector | v | T | S | Numbers |
|---|---|---|---|---|
| upper_G | upper_s | U | created (w = r) | α = 2^-3, γ = 2^-4, η = 2^-4, f = 2^-4 |
| outer | V | Y | created (w = U) | α = 2^-1, γ = 2^-6, η = 2^-1, f = 2^-2 |
| lower_H | r | Y | created (w = lower_s) | α = 2^-25, γ = 1 − 2^-25 − 2^-5, η = 2^-25, f = 2^-26 |
| lower_G | lower_s | V | created (w = r) | α = 2^-2, γ = 2^-4, η = 2^-3, f = 2^-3 |
| upper_F (X side) | upper_F_s | X | upper_F_v | ρ = 2^-3, f = 2^-2 |
| upper_F (U side) | upper_F_s | U | upper_F_v | ρ = 2^-3, f = 2^-2 |
| lower_F (Y side) | lower_F_s | Y | lower_F_v | ρ = 2^-5, f = 2^-2 |
| lower_F (V side) | lower_F_s | V | lower_F_v | ρ = 2^-5, f = 2^-2 |

For the pockets, β was taken as the smaller of "half of the width" and f / 4, and δ = β / 8.

What was found.

- The detectors do not have to be small. They work even when the sealing vertex of outer is placed halfway along the way from V to Y, and that of upper_G at 1/8 of the way from upper_s to U. What a detector looks at is direction, not scale.
- What could not be made coarser is that upper_s and lower_s are very close to r (2^-21, 2^-19), and the detector lower_H of r (2^-25). Our view is that, because upper_s and lower_s have large curvature, moving them away from r makes the centroid of the subtree beyond them shift away from the direction of the satellites (upper_F_s, lower_F_s).
- The margin became larger. The margin of the inequalities of the clauses is, for the leaves, 2^-23.8 times |D⁰| (2^-47.1 times for the cap of section 6).

Checks (`tools/small/certify_descend.py`, `python -m durer.solid_of`; the results are in `output/small/shallow/`).

| Check | Result |
|---|---|
| The faces and the edge numbers are the same as the template's, strictly convex (exact) | Passed |
| All rooted forests overlap (`fo_zdd`, first-order model) | 0 remain. 436 leaves, 930 seeds |
| The clauses cover all rooted forests (`durer.cover`, ZDD) | 0 remain |
| The solid (276 vertices, 548 faces) is strictly convex at all 822 edges, and the cells touch only along the 6 edges of the tetrahedron (integers, exact) | Passed |
| Range in which the clauses hold in the 4 cells (`durer.certify`, interval arithmetic) | **0 < s ≤ 2^-40** (leaves 436/436, seeds 930/930). At 2^-32, 2 leaves fail |

That is, if the lemmas of [proof.md](proof.md) are correct, this solid cannot be edge-unfolded for 0 < s ≤ 2^-40. A much milder squeeze suffices than the range for the solid of the template (2^-128, or 2^-72 with the clauses replaced).

Written as single numbers, the coordinates still need nearly 168 bits (when rounded to 96 bits, the pockets of lower_H stick out of their triangles). Only the surroundings of lower_H are deep, so if that part can be made shallower, the numbers themselves will also become shorter.

## 9. Coordinates of the cap with 41 interior vertices

The cap of section 8 of [small.md](small.md) (`python -m durer.unit`) is placed by formulas from the start. The rim is X = (0, 0), U = (1, 0), Y = (0, 1).

| Vertex | Formula |
|---|---|
| r | (7/32, 7/16) |
| s | r + 2^-20 (U − r) + 2^-25 (Y − r) |
| F | s + 2^-8 (U − s) + 3·2^-9 (Y − s) |
| S_r | r + 2^-25 (Y − r) + (1 − 2^-25 − 2^-53)(s − r) |
| S_s | s + 2^-27 (U − s) + 2^-16 (r − s) |
| S_F | F + 3·2^-11 (Y − F) + 2^-10 (U − F) |

The detectors (watched vertex v, sealing vertex S, far vertex T) have the same structure, all 5 of them.

- Anchor y = v + (1 − 2^-9)(S − v) + 2^-(15+k) (T − v). k is the exponent of the power of 2 nearest to |T − v| / |S − v|; the anchor is before S by 2^-9 of |S − v|, and is shifted toward the side of T by about 2^-6 of that.
- The pockets are the same as `pocket` of section 6 (the base is at the point 2^-20 of the way from y to the apex; the width of the base is 2^-36 and the displacement of j is 2^-56, all as ratios to the distance from y to the apex; when the pocket does not fit in the face, the width is set to half of the length that fits). One has S as its apex, and the other has T.

The height of every vertex is "above the face it enters, half of the largest prominence that keeps the cap convex" (ρ = 1/2; only r has height 1).

The version with coarser exponents (section 8 of [small.md](small.md), `--shallow`) has the same formulas; only the numbers differ.

| Vertex | Formula (coarser version) |
|---|---|
| s | r + 2^-14 (U − r) + 2^-18 (Y − r) |
| F | s + 2^-5 (U − s) + 3·2^-6 (Y − s) |
| S_r | r + 2^-19 (Y − r) + (1 − 2^-19 − 2^-47)(s − r) |
| S_s | s + 2^-21 (U − s) + 2^-16 (r − s) |
| S_F | F + 3·2^-5 (Y − F) + 2^-4 (U − F) |

The anchor is y = v + (1 − 2^-6)(S − v) + 2^-(9+k) (T − v); the pockets are placed at the point 2^-7 of the way from y to the apex, the width of the base is 2^-9, and the displacement of j is 2^-11 (ratios).

With the values exactly as given by these formulas (rational numbers), the first-order model passes; with the values rounded to 2^-168 in the plane and 2^-296 in height (`output/small/unit/cap/template.json`), the checker passes. The rounding is done each time a vertex is placed, so later vertices are placed relative to the rounded points.

## 10. Usage

```
make -C cpp/survivor_loop all                                   # fo_zdd
PYTHONPATH=python python3 -m durer.axis show                    # rules of the template (no rounding)
PYTHONPATH=python python3 -m durer.axis show --rules output/small/simple/rules.json
PYTHONPATH=python python3 -m durer.axis check --rules output/small/simple/rules.json      # about 1.5 minutes
PYTHONPATH=python python3 -m durer.axis certify --rules output/small/simple/rules.json --out output/small/simple/cap71
PYTHONPATH=python python3 -m durer.gadget clean                  # cap by parts, first-order model (about 1 minute)
make simple                                                     # rebuild and check the 2 caps and the solids (about 10 minutes)
PYTHONPATH=python python3 -m durer.unit game                    # frame game of the cap with 41 interior vertices (a few seconds)
PYTHONPATH=python python3 -m durer.unit build                   # the same cap, first-order model on the rational values (about 15 seconds)
make unit                                                       # round, then the checker and the checks of the solid (also the coarser version; about 5 minutes)
```

`output/small/simple/rules_stage1.json` is the state after step 1 of section 3 has been done.
