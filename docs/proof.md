# Proof draft: Barish's solid has no net for any squeeze 0 < s ≤ 2^-128

This document collects the proof draft, written without Lean, for the claim that Barish's solid (276 vertices, 548 faces), squeezed vertically by the factor s, has no net (no edge unfolding without overlap). The argument relies on a computer and consists of the following two kinds of parts.

- **The part that a person reads and checks**: the lemmas and theorems of sections 2–8. They use only elementary plane geometry and induction.
- **The part that a computer checks**: finitely many inequalities (exact rationals, and intervals rounded outward) and the counting of a finite set (ZDD). It is summarized in section 9.

From Barish's repository we used only the coordinate tables (`incoming/`). We read the overview in his README. We did not read his Lean proofs and did not run them.

**Status (2026-11-28)**: the computer part all passes. The proofs of the lemmas were written by Claude (Fable 5.2) and have not yet been checked by Shiota and Kamata. Until that check is done, this document is treated as a "proof draft".

## 1. Claim

**Main theorem.** The convex polyhedron obtained by squeezing the solid vertically by the factor s (0 < s ≤ 2^-128) has no net. That is, when it is cut along edges and opened into the plane in one piece, the interiors of two faces overlap, however it is cut.

The range of Barish's claim is 0 < s ≤ 2^-32768, which is contained in the range above.

Outline of the argument:

1. In a net of the solid, one of the 4 cells (the copies of the template glued onto the solid) opens while staying connected through its own edges alone. The way it is cut is a "rim-rooted forest" (Lemma 1).
2. Every rim-rooted forest satisfies one of 28,487 "clauses" (902 seed paths and 27,585 leaves) (Theorem B, counting with a ZDD).
3. When the cell is opened by a forest that satisfies a clause, two faces determined by the clause overlap for every 0 < s ≤ 2^-128 (Theorem A, Lemmas 2–7 and the inequalities of the certificate).

## 2. Setting and notation

Fix one cell.

- **Plan**: let P_u ∈ ℚ² be the position of vertex u in the plan and ζ_u ∈ ℚ its height. For a row (X, Y, Z) of the table of the solid, P = (X, Y)/2^168 and ζ = Z/2^312. All faces are triangles, and they are oriented counterclockwise in the plan.
- **Surface**: the cell with squeeze s is the piecewise linear surface z = s ζ(x) over the plan (ζ is linear on each face). Let g_f ∈ ℚ² be the gradient of ζ on face f, and let G = max_f |g_f|.
- **Rim and interior**: rows 0, 1, 2 are called the rim vertices, and the other 68 vertices the interior vertices.
- **Stretch of a face**: let m_f = √(1 + s²|g_f|²), M_f = I + (m_f − 1) ĝ_f ĝ_fᵀ (ĝ_f is the unit vector in the direction of g_f; if g_f = 0 then M_f = I), and ε = max_f (m_f − 1). We have ε ≤ s²G²/2. M_f is symmetric with eigenvalues 1 and m_f, so for every vector w, |w| ≤ |M_f w| ≤ (1 + ε)|w| and |M_f w − w| ≤ ε|w|.
- **Rim-rooted forest**: a set F of interior edges that has no cycle, in which every component contains exactly one rim vertex, and that covers all vertices. The edges of F are called "cut edges", and the other interior edges "glued edges". For an interior vertex u, the first vertex on the path toward the rim (the parent) p(u) is determined. We write T_u for the set consisting of u and its descendants.
- **The glued edges are a spanning tree of the faces**: adding the rim edges 0-1 and 0-2 to a rim-rooted forest F gives a spanning tree of the graph of the cell (the plane graph in which the outer face is also counted as one face). In a plane graph, the edges that are not in a spanning tree form a spanning tree of the dual graph. The edges that are not in it are the 136 glued edges and the rim edge 1-2. In the dual graph the outer face is joined to its neighbors only through rim edges, so it is a leaf attached only through the edge 1-2; when it is removed, the glued edges form a spanning tree of the 137 faces.
- **Unfolding**: the first fundamental form of the map that sends a point x of the plan of face f to the point (x, sζ(x)) on the surface is I + s² g_f g_fᵀ = M_f². Hence a map that places face f isometrically in the plane, preserving orientation, must have the form U_f(x) = R(φ_f) M_f x + τ_f (R(φ) is the rotation by the angle φ). The unfolding by a forest F is a family of such U_f in which the U of two faces sharing a glued edge agree on that edge. Since the glued edges form a spanning tree of the faces, the unfolding is determined uniquely up to a congruence of the whole.
- **Overlap**: the unfolding is said to overlap when U_f(interior of f) ∩ U_g(interior of g) ≠ ∅ for distinct faces f, g.
- **Angle deficit**: for an interior vertex u, δ_u(s) = 2π − (the sum of the angles of the faces meeting at u). We write κ_u = Σ_{x ∈ T_u} δ_x.
- **Vectors of the plane** are identified with complex numbers. J(x, y) = (−y, x) is multiplication by i, and cross(a, b) = a_x b_y − a_y b_x.

## 3. Lemma 0 and Lemma 1 (the solid and the cells)

The vertices A, B, D, C of the solid are at the corners (0,0), (1,0), (0,1), (1,1) of the unit square in the plan. Cells 0 and 1 lie over the triangles ABD and BCD, and cells 2 and 3 over the triangles ABC and ADC (`durer.cells check`). Let L be the height of the piecewise linear surface formed by cells 0 and 1 together, and U the height of the piecewise linear surface formed by cells 2 and 3 together (both are piecewise linear functions on the square).

**Lemma 0.** L is convex, U is concave, L = U on the boundary of the square, and L ≤ U in its interior. Therefore the squeezed solid {(x, y, z) : sL(x, y) ≤ z ≤ sU(x, y)} is a convex polyhedron, and its faces are the 548 triangles of the 4 cells.

**Proof.** The only vertices in the interior of the square are the interior vertices of cells 0 and 1 (the diagonal BD is a single edge). L is strictly convex across every edge of the triangulation (including BD) (a test on 822 edges). Near an interior vertex u, by the proof of Lemma 2, L is the maximum or the minimum of the linear functions of the faces meeting at u, and since it is convex across the edges it is the maximum. Hence L is convex near each point of the interior of the square, and since it is continuous on a convex region it is convex. In the same way U is concave. The 4 sides AB, BC, CD, DA of the square are edges of the tetrahedron and are shared by the lower cells and the upper cells, so L = U on the boundary. U − L is concave and 0 on the boundary, so it is at least 0 in the interior. The solid is the intersection of the region above the graph of a convex function and the region below the graph of a concave function, so it is convex, and its boundary is the union of the two graphs. Since adjacent faces do not lie in the same plane (strictly convex), the faces are exactly the 548 triangles. ∎

**Lemma 1.** In every edge-unfolding net of the (squeezed) solid, at least one of the 4 cells has its 137 faces connected through the glued interior edges of that cell alone. The interior edges cut in that cell form a rim-rooted forest F, and the part of the net made of the faces of that cell is congruent to the unfolding of the cell by F.

**Proof.** The only edges shared by faces of different cells are the 6 edges of the tetrahedron, and each of them is a single edge of the solid (`durer.cells check` verifies this with integers). The net is a tree that joins the 548 faces by glued edges. Suppose that the faces of cell k split into c_k connected pieces under the glued interior edges of cell k. Then there are Σc_k pieces in total, and at most 6 glued edges join them, so Σc_k − 1 ≤ 6. If c_k ≥ 2 for all 4 cells, then Σc_k ≥ 8, a contradiction. Hence there is a cell with c_k = 1.

Let F be the set of interior edges cut in that cell. The cut edges of a net form a spanning tree of the vertices of the solid, so F has no cycle. A path of cut edges from an interior vertex u to another vertex of the solid goes through interior edges of the cell and first arrives at a rim vertex, so u is connected to a rim vertex in F. If a path of F joined 2 rim vertices, that path would divide the cell (a disk) into two, and the faces on the two sides would not be connected through glued interior edges, contradicting c_k = 1. Hence F is a rim-rooted forest. There are 204 − 68 = 136 glued interior edges and they connect 137 faces, so they form a tree, and this part of the net is exactly the unfolding of the cell by F. ∎

## 4. Lemma 2 (the formula for the angle deficit)

For an interior vertex u, let f_1, …, f_k be the faces around u in counterclockwise order, let Π_u be the polygon obtained by joining the gradients g_{f_1}, …, g_{f_k} in order, and let c_u be its area.

**Lemma 2.** If Π_u is strictly convex and counterclockwise, then δ_u(s) = ∫_{sΠ_u} (1 + |x|²)^{-3/2} dx. In particular

    s² c_u (1 − ξ) ≤ δ_u(s) ≤ s² c_u,   ξ := (3/2) G² s².

**Proof.** Adjacent faces f_j, f_{j+1} share an edge leaving u, and ζ is continuous on it, so g_{f_{j+1}} − g_{f_j} is orthogonal to that edge. Let d_j be the unit vector in the direction of the edge leaving u that is shared by f_j and f_{j+1}; then we can write g_{f_{j+1}} − g_{f_j} = t_j J d_j (t_j ≠ 0). The outward normal of this edge of Π_u is sign(t_j) d_j. In a strictly convex counterclockwise polygon, the outward normal of the edges turns counterclockwise by an angle between 0 and π each time we advance by one edge. On the other hand, from d_{j−1} to d_j the direction turns counterclockwise by the angle of face f_j (between 0 and π). So if sign(t_j) changed on the way, the normal would turn by an angle between π and 2π, a contradiction. Hence sign(t_j) does not depend on j. The normal cone of Π_u at the vertex g_{f_j} (the set of directions for which the inner product is maximal at that vertex) is the cone spanned by the outward normals sign(t) d_{j−1}, sign(t) d_j of the two adjacent edges, and this is the angular sector of f_j (when the sign is positive) or its negative (when the sign is negative). In the former case ζ(x) = ζ_u + max_j g_{f_j}·(x − P_u) near u (convex); in the latter case it is the min (concave). In either case the solid is a convex cone near u, and the set of its outward unit normals (the spherical image) is the spherical convex polygon whose vertices are the unit normals of the faces n_j ∝ (s g_{f_j}, −1) (in the convex case; in the concave case (−s g_{f_j}, 1)).

The angle deficit of a vertex of a convex polyhedron equals the area of its spherical image. This is a classical fact. The side lengths of the spherical image are the exterior angles of the dihedral angles, its interior angles are π − (face angle), and the area of a spherical k-gon is (the sum of the interior angles) − (k − 2)π, so area = kπ − Σ(face angles) − (k − 2)π = δ_u.

Map the hemisphere to the plane z = −1 (z = 1 in the concave case) by the central projection from the origin. Arcs of great circles are mapped to segments, so the spherical image is mapped to the polygon sΠ_u (−sΠ_u in the concave case). In the coordinate x of this plane, the area element of the sphere is (1 + |x|²)^{-3/2} dx. The points of sΠ_u satisfy |x| ≤ sG, so the integrand lies between (1 + s²G²)^{-3/2} ≥ 1 − (3/2)s²G² and 1. ∎

`durer.certify` verifies exactly, with rationals, that Π_u is strictly convex and counterclockwise at all 68 vertices (for every edge, all the other vertices are on its left side). c_u is an exact rational and has the same value in the 4 cells. Numerical comparison: for the 4 cells and s = 2^-128, the value 1 − δ_u/(s²c_u) obtained from the directly computed angle deficit (120 digits) was between 0 and ξ at all 68 vertices.

## 5. Lemma 3 (the angular displacement of the faces)

**Lemma 3.** Let ε ≤ 1/2. Take the unfolding by a forest F so that φ_A = 0 for a face A. Then φ_f can be chosen so that |φ_f| ≤ Φ := 544 ε for every face f.

**Proof.** Take faces f, g sharing a glued edge, and let w be the unit vector of that edge in the plan. Since U_f and U_g agree on the edge, R(φ_f) M_f w = R(φ_g) M_g w. That is, R(φ_g − φ_f) maps M_g w to M_f w. A vector within distance ε of the unit vector w makes an angle of at most arcsin ε with w, so the angle between M_f w and M_g w is at most 2 arcsin ε ≤ 4ε (arcsin ε ≤ 2ε for 0 ≤ ε ≤ 1/2). So we determine φ step by step from A along the tree of glued edges, so that the difference at each step is at most 4ε. There are 137 faces, so the number of steps from A is at most 136, and |φ_f| ≤ 136 · 4ε. ∎

## 6. Lemma 4 (the displacement identity)

Let v be a vertex (interior or on the rim), and let A, B be distinct faces containing v. Arrange the faces around v counterclockwise as A = F_0, F_1, …, F_m = B, and let x_j be the edge between F_{j−1} and F_j. We call X = {x_1, …, x_m} "the counterclockwise arc from A to B".

For a forest F, assume that the edge from v to its parent is not in X (if v is a rim vertex, this condition is not needed). Every cut edge of X is an edge to a child of v. Let W be the set of vertices that hang from v through the edges of X (the children at the far ends of the cut edges of X, and their descendants).

For u ∈ W, let g_0(u), …, g_r(u) be the faces around u in counterclockwise order, starting just after the edge (u, p(u)), and set

    E_u := U_{g_0(u)}(P_{p(u)}) − U_{g_0(u)}(P_u)

(the unfolding of the edge from u to its parent, seen within the face g_0(u)).

**Lemma 4.**  U_B(P_v) − U_A(P_v) = Σ_{u ∈ W} (e^{−iκ_u} − 1) E_u.

When X is the clockwise arc from A to B (the counterclockwise arc from B to A), exchanging A and B gives U_B(P_v) − U_A(P_v) = −Σ_{u ∈ W} (e^{−iκ_u} − 1) E_u.

**Proof.** For an interior vertex u, we show the following two statements by induction on |T_u|.

- (i) If the rotation R(ω_u) maps the vector U_{g_0(u)}(P_{p(u)}) − U_{g_0(u)}(P_u) to U_{g_r(u)}(P_{p(u)}) − U_{g_r(u)}(P_u), then ω_u ≡ −κ_u (mod 2π).
- (ii) Δ_u := U_{g_r(u)}(P_u) − U_{g_0(u)}(P_u) = Σ_{x ∈ T_u, x ≠ u} (e^{−iκ_x} − 1) E_x.

Going counterclockwise around u from g_0 to g_r, we cross in order the edges y_1, …, y_r other than the edge (u, p(u)). Each y_j is a glued edge or a cut edge to a child c of u (the only cut edge of u that does not go to a child is the edge to the parent). When y_j is the edge to a child c, seen from c, the face just after the edge (c, u) counterclockwise is g_{j−1}(u) and the face just before it is g_j(u). That is, g_0(c) = g_{j−1}(u) and g_r(c) = g_j(u).

(i): The unfolding preserves angles and orientation. Within a face g_j, the directions of the unfoldings of the two edges leaving u differ by the face angle α_j. At a glued edge y_j, the unfolding of the edge is the same in the faces on both sides, so the direction does not change. At a cut edge y_j (child c), by the induction hypothesis, the direction seen in g_{j−1} and the direction seen in g_j differ by ω_c ≡ −κ_c. Adding everything up, the direction of the edge (u, p(u)) differs between g_0 and g_r by Σ_j α_j + Σ_c ω_c ≡ (2π − δ_u) − Σ_c κ_c ≡ −κ_u.

(ii): U_{g_j}(P_u) − U_{g_{j−1}}(P_u) is 0 if y_j is a glued edge. If y_j is a cut edge to a child c, then by the definition of ω_c in (i)

    U_{g_j}(P_u) − U_{g_j}(P_c) = e^{iω_c} ( U_{g_{j−1}}(P_u) − U_{g_{j−1}}(P_c) ) = e^{−iκ_c} E_c

and therefore

    U_{g_j}(P_u) − U_{g_{j−1}}(P_u) = (e^{−iκ_c} − 1) E_c + ( U_{g_j}(P_c) − U_{g_{j−1}}(P_c) ) = (e^{−iκ_c} − 1) E_c + Δ_c.

Summing over j and applying the induction hypothesis to Δ_c gives (ii).

Finally, we do the same computation around v from F_0 = A to F_m = B. The cut edges of X are only edges to children, so U_B(P_v) − U_A(P_v) = Σ_{x_j a cut edge, child c} [ (e^{−iκ_c} − 1)E_c + Δ_c ] = Σ_{u ∈ W} (e^{−iκ_u} − 1) E_u. ∎

## 7. Lemma 5 (the first-order term and the error)

In the situation of Lemma 4, take the unfolding with U_A(x) = M_A (x − P_v) (φ_A = 0, U_A(P_v) = 0). Set d := U_B(P_v). Let σ be −1 if X is a counterclockwise arc and +1 if it is a clockwise arc.

**Lemma 5.** Let ε ≤ 1/2. For a set of vertices W⁺ that contains W (a set of interior vertices that does not contain v), set

    K := Σ_{x ∈ W⁺} c_x,   Λ := (the sum of the lengths, in the plan, of the edges with both endpoints in W⁺ ∪ {v})

Then

    d / s² = σ J( Σ_{x ∈ W} c_x (P_v − P_x) ) + r,
    |r| ≤ ξ Σ_{x ∈ W⁺} c_x |P_v − P_x| + K Λ ( (1 + ε) K s² / 2 + ε + Φ ).

**Proof.** We show the case of a counterclockwise arc (for a clockwise arc only the sign changes). Setting w_u := P_{p(u)} − P_u, we have E_u = R(φ_{g_0(u)}) M_{g_0(u)} w_u. We split

    (e^{−iκ} − 1) E = −iκ w + (e^{−iκ} − 1 + iκ) E − iκ (E − w)

into these three terms. Since |e^{−iκ} − 1 + iκ| ≤ κ²/2, |E_u| ≤ (1 + ε)|w_u| and |E_u − w_u| ≤ |R(φ)(M w − w)| + |R(φ)w − w| ≤ (ε + Φ)|w_u| (Lemma 3), Lemma 4 gives

    | d + i Σ_{u ∈ W} κ_u w_u | ≤ Σ_{u ∈ W} κ_u |w_u| ( (1 + ε) κ_u / 2 + ε + Φ ).

On the other hand, Σ_{u ∈ W} κ_u w_u = Σ_{x ∈ W} δ_x Σ_{u ∈ W, x ∈ T_u} w_u = Σ_{x ∈ W} δ_x (P_v − P_x) (the u ∈ W with x ∈ T_u are the vertices on the path of the forest from x to the child of v, and the sum of the w_u is P_v − P_x).

By Lemma 2, δ_x = s² c_x (1 − ξ_x) with 0 ≤ ξ_x ≤ ξ. Hence −i Σ δ_x (P_v − P_x) = s² σJ(Σ c_x (P_v − P_x)) + (a term of size at most s² ξ Σ_{x ∈ W} c_x|P_v − P_x|). Also κ_u ≤ Σ_{x ∈ W} δ_x ≤ s² K, and the edges (u, p(u)) for u ∈ W are pairwise distinct edges with both endpoints in W ∪ {v}, so Σ_{u ∈ W}|w_u| ≤ Λ. Combine the above. ∎

## 8. Lemma 6 (overlap) and Theorem A

**Lemma 6.** Suppose that a triangle T_A in the plane has the vertex 0 and the edge vectors α_1, α_2 leaving it, and that a triangle T_B has the vertex d and the edge vectors β_1, β_2 leaving it. Suppose that among the 4 unit vectors α̂_1, α̂_2, −β̂_1, −β̂_2 there are two, u_1 and u_2, such that cross(u_1, u_2) > 0, d = λu_1 + μu_2, λ > 0 and μ > 0. Let h_A be the distance from 0 to the line of the opposite side of T_A, and h_B the distance from d to the line of the opposite side of T_B. If λ + μ < min(h_A, h_B), then the interiors of T_A and T_B intersect.

**Proof.** Set C_A := {xα_1 + yα_2 : x, y ≥ 0} and C_B := {xβ_1 + yβ_2 : x, y ≥ 0}. T_A is the intersection of C_A with the half-plane on the side of 0 bounded by the line of the opposite side, so a point a in the interior of C_A with |a| < h_A is in the interior of T_A. In the same way, if b is a point in the interior of C_B with |b| < h_B, then d + b is in the interior of T_B.

Set w_A := α̂_1 + α̂_2 ∈ int C_A and w_B := β̂_1 + β̂_2 ∈ int C_B. For small t > 0, write d − t(w_A − w_B) = λ_t u_1 + μ_t u_2; since λ_t, μ_t are continuous in t, we can arrange that λ_t, μ_t > 0 and λ_t + μ_t + 2t < min(h_A, h_B). Of the two terms on the right-hand side, let a' be the sum of those whose u_k is an α̂, and let b' be the negative of the sum of those whose u_k is a −β̂. Then a' ∈ C_A, b' ∈ C_B, a' − b' = d − t(w_A − w_B), and |a'|, |b'| ≤ λ_t + μ_t. Setting a := a' + t w_A and b := b' + t w_B, we get a ∈ int C_A, b ∈ int C_B, a − b = d, |a| < h_A and |b| < h_B. Hence a = d + b is in the interiors of both T_A and T_B. ∎

**Clause.** A condition on forests is called a clause when a vertex v, faces A, B containing v, an arc X from A to B (with sign σ) and sets of vertices W_known ⊂ W_known ∪ W_open are fixed for it and, in every forest that satisfies the condition,

- the edge from v to its parent is not in X, and
- the set W of vertices that hang from v through X satisfies W_known ⊂ W ⊂ W_known ∪ W_open.

Let W⁺ := W_known ∪ W_open, and define the following (s₀ = 2^-128; ε₀ := s₀²G²/2, Φ₀ := 544ε₀, ξ₀ := (3/2)G²s₀². We assume ε₀ ≤ 1/2).

    D⁰ := σ J( Σ_{x ∈ W_known} c_x (P_v − P_x) ),
    R⁰ := Σ_{x ∈ W_open} c_x |P_v − P_x|,
    e₁ := ξ₀ Σ_{x ∈ W⁺} c_x |P_v − P_x| + K Λ ( (1 + ε₀) K s₀² / 2 + ε₀ + Φ₀ ),
    ρ := R⁰ + e₁,   η := Φ₀ + 2ε₀,   t := ρ + η (|D⁰| + ρ).

Let the generating vectors in the plan be the two edges a_1, a_2 of A leaving v and the negatives −b_1, −b_2 of the two edges of B leaving v. Let h be the smaller of the distances, in the plan, from v to the opposite side in A and in B.

**Theorem A.** If two of the 4 generating vectors, g_i and g_j, satisfy

- (C1) cross(D⁰, g_j) > t |g_j|
- (C2) cross(g_i, D⁰) > t |g_i|
- (C3) cross(g_i, g_j) > 2η |g_i| |g_j|
- (C4) 2 s₀² (|D⁰| + ρ) |g_i| |g_j| < h ( cross(g_i, g_j) − 2η |g_i| |g_j| )

then, for every 0 < s ≤ s₀ and for the unfolding by every forest that satisfies the clause, the interiors of face A and face B overlap.

**Proof.** Fix s ≤ s₀. Then ε ≤ ε₀, Φ ≤ Φ₀ and ξ ≤ ξ₀. Take the unfolding with U_A(x) = M_A(x − P_v) and let d = U_B(P_v). Applying Lemma 5 with W⁺ and bounding the contribution of the vertices of W_open by R⁰, we get d/s² = D⁰ + r' with |r'| ≤ ρ.

U_A(A) has the vertex 0 and the edge vectors M_A a_k, and U_B(B) has the vertex d and the edge vectors R(φ_B) M_B b_k. The direction of M_A a_k is within arcsin ε ≤ 2ε of that of a_k, and the direction of R(φ_B)M_B b_k is within Φ + 2ε of that of b_k, so the 4 unit vectors u_k in the unfolding satisfy |u_k − ĝ_k| ≤ η with respect to the ĝ_k of the plan.

For u_i, u_j: cross(u_i, u_j) ≥ cross(ĝ_i, ĝ_j) − 2η > 0 (C3). Writing d = λu_i + μu_j, we have λ = cross(d, u_j)/cross(u_i, u_j) and μ = cross(u_i, d)/cross(u_i, u_j). cross(d, u_j) ≥ cross(d, ĝ_j) − η|d| ≥ s² ( cross(D⁰, ĝ_j) − ρ − η(|D⁰| + ρ) ) > 0 (C1). In the same way μ > 0 (C2). Also λ + μ ≤ 2|d| / (cross(ĝ_i, ĝ_j) − 2η) ≤ 2s²(|D⁰| + ρ) / (cross(ĝ_i, ĝ_j) − 2η) < h (C4).

The area of an unfolded triangle is m times that in the plan (det M = m), and the length of the opposite side is at most m times that in the plan, so the distance from the vertex to the opposite side is not smaller than in the plan. Hence h ≤ min(h_A, h_B). By Lemma 6, the interiors of U_A(A) and U_B(B) intersect. ∎

The proof uses only that ε, Φ, ξ, e₁ and s² are increasing in s. So, once (C1)–(C4) are verified one time at s₀, the conclusion holds for all s with 0 < s ≤ s₀.

### Leaves

The condition of a leaf (v, A, B, X, tracked vertices u_1…u_k, pattern p_1…p_k) is "the edge from v to its parent is not in X, and for each u_i, u_i hangs from v through X if and only if p_i = 1". Here v is an interior vertex. This is a clause as it stands, with W_known = {u_i : p_i = 1} and W_open = (the interior vertices other than v and the tracked vertices).

### Seed paths (Lemma 7)

A seed path is a sequence of faces f_0, …, f_k (neighbors in the sequence share the edges e_1, …, e_k), and its condition is "e_1, …, e_k are all glued edges". Let A = f_0 and B = f_k, and let v be a vertex shared by A and B.

Let G' be the graph with e_1, …, e_k and the vertex v removed. Let I be the set of vertices other than v that are not connected, within G', to a rim vertex other than v. Set X_I := {edges (v, c) : c ∈ I, and not one of e_1…e_k}.

**Lemma 7.** For a forest F in which e_1, …, e_k are all glued edges: (a) Every vertex of I hangs from v through an edge of X_I. (b) Every vertex that hangs from v through an edge of X_I is in I. (c) The edge from v to its parent is not in X_I. Therefore, if there is an arc X from A to B with X_I ⊂ X ⊂ X_I ∪ {e_1, …, e_k}, then this seed is a clause with W_known = I and W_open = ∅.

**Proof.** (a) The path of the forest from u ∈ I to its root (a rim vertex) goes only through cut edges, and a cut edge is not an e_j. If this path did not pass through v, then u would be connected within G' to a rim vertex other than v, contradicting the definition of I (if the root is v itself, the path ends at v). Let c be the vertex just before v. The part from u to c is a path of G', so c ∈ I, and the edge (v, c) is a cut edge, so it is in X_I. (b) If u hangs through an edge (v, c) ∈ X_I, then the path of the forest from u to c is a path of G' that does not pass through v, so u is in I, as c is. (c) If the edge from v to its parent p were in X_I, then p ∈ I; but the path of the forest from p to the root does not pass through v, so p is connected in G' to a rim vertex other than v, a contradiction. The last claim: the edges of X ∖ X_I are glued edges, so nothing hangs through them, and none of them is the edge to the parent. ∎

When A and B share an edge, each of the 2 shared vertices is tried as v, and it is enough that one of them passes.

## 9. Theorem B (the cover) and the main theorem

**Theorem B.** Every rim-rooted forest of the graph of the cell satisfies the condition of at least one of the 902 seeds of `output/proof/seeds.jsonl` or the 27,585 leaves of `output/proof/leaves.jsonl`.

**Proof (computation).** The rim-rooted forests correspond one to one to the spanning trees of the graph that contain the rim edges 0-1 and 0-2. When the forests that satisfy the condition of a seed and then the forests that satisfy the condition of a leaf are removed from their ZDD (450781154655071015184042386828186604506624 forests), 0 remain (`python -m durer.cover`; the result is `output/proof/cover.json`). The graph is the same in the 4 cells. ∎

In this computation, only the correctness of the removing side (a forest that is removed always satisfies the condition of that clause) matters for the main theorem. Before the computation, `durer.cover` checks the following: that the order of the edges in `template.json` of the 4 cells is the same as the rows of the graph passed to the ZDD, that the rim edges are the first 3 edges, that the rim edges 0-1 and 0-2 are forced, and that every leaf belongs to an interior vertex. The filter for the leaves (`BranchFilter`) is built so that it answers "does not satisfy the condition" for an edge set that is not a rim-rooted forest, so even if these assumptions fail, it does not remove a forest that does not satisfy the clause.

**Proof of the main theorem.** Let 0 < s ≤ 2^-128, and suppose that the squeezed solid has an edge-unfolding net. By Lemma 1, some cell is opened in one piece by a rim-rooted forest F. By Theorem B, F satisfies the condition of some seed or leaf. For that clause, `durer.certify` has verified, in all 4 cells, that there is a pair of generating vectors satisfying (C1)–(C4). By Theorem A, the interiors of two faces of that cell overlap. This contradicts its being a net. ∎

## 10. What the computer checks

| What | How | Command | Result |
|---|---|---|---|
| Reading of the coordinates, the tables of the cells, convexity, the premises of Lemma 1 | integers | `make check` (`durer.check_template`, `durer.cells check`) | `output/template/checks.txt`, `output/cells/checks.txt` |
| Π_u strictly convex and counterclockwise, c_u, G², (C1)–(C4) | rationals, and intervals whose endpoints are integer multiples of 2^-4096 (rounded outward with floor and ceiling) | `python -m durer.certify --template-json data/cells/cell<k>/template.json --leaves output/proof/leaves.jsonl --seeds output/proof/seeds.jsonl --s0-log2 128` | `output/proof/certificate_cell<k>.json`: in all 4 cells, leaves 27,585/27,585, seeds 902/902 |
| Theorem B | integer counting with a ZDD (TdZdd) | `python -m durer.cover` | `output/proof/cover.json`: 0 remaining |

The certificate and the cover read the same files (the SHA-256 is recorded in both). `durer.certify` runs with the standard library alone and does not import the code that made the clauses (`durer.firstorder`).

Margins in the certificate: in (C1) and (C2), the left-hand side minus the right-hand side is at least 2^-48.3 times |D⁰| for the leaves and at least 2^-71.2 times for the seeds (the same values in the 4 cells). Of t on the right-hand side, the part other than R⁰ (the upper bound e₁ on the error and the terms with η) is at most 2^-230 times |D⁰| for the leaves (at most 2^-259.5 in cell 0, at most 2^-230.9 in the tilted cell 1). That is, the upper bound on the error is smaller than the margin by 180 bits or more, and the coarse estimates are enough.

If s₀ is set to 2^-96, exactly 1 leaf no longer passes, in a tilted cell (at 2^-128 all pass). This is why the range is taken to be 0 < s ≤ 2^-128.

### Another set of clauses (2026-11-29)

The inequalities of Theorem A are verified clause by clause, and Theorem B is the claim that "the list of clauses covers all forests", so the same argument can be used as it is with a different list of clauses (replace s₀ of section 8 and the list of section 9). Later, a smaller list (421 leaves and 563 seeds, 984 in total) was prepared by a different construction ([small.md](small.md), section 2; `output/small/cover984/`). With the same two checkers and s₀ = 2^-72, it passed as follows.

| What | Command | Result |
|---|---|---|
| (C1)–(C4) | `python -m durer.certify --template-json data/cells/cell<k>/template.json --leaves output/small/cover984/leaves.jsonl --seeds output/small/cover984/seeds.jsonl --s0-log2 72` | in all 4 cells, leaves 421/421, seeds 563/563 (0 < s ≤ 2^-72; at 2^-68, 4 leaves fail) |
| Theorem B | `python -m durer.cover --leaves … --seeds … --work … --out …` | 0 remaining |

The range of the claim (section 1) is left at 0 < s ≤ 2^-128. With this set, the same lemmas would give the statement up to 0 < s ≤ 2^-72, but the range will be widened only after the lemmas have been checked. The tool that makes the clauses (`fo_zdd`) is not part of the proof; the checking is done by the two checkers above.

### Another solid (2026-11-29)

The same two checkers can be used as they are for a solid made from a different cap. For the solid (168 vertices, 332 faces) obtained by gluing the cap with 41 interior vertices ([small.md](small.md), section 8) onto the 4 faces of a tetrahedron, the following passed (`output/small/unit/`, `make unit`).

| What | Command | Result |
|---|---|---|
| The premises of Lemmas 0 and 1 (closed, strictly convex, the cells meet each other only along the 6 edges of the tetrahedron, the 4 cells have the same numbering as the cap) | `python -m durer.solid_of` (integers) | all passed (`solid/checks.txt`) |
| (C1)–(C4) | `python -m durer.certify` (4 cells, s₀ = 2^-128) | leaves 353/353, seeds 546/546 |
| Theorem B | `python -m durer.cover --cap … --cells …` | 0 remaining |

The claim of this document (section 1) is about Barish's solid, and that has not been changed. Lemmas 2–7 are written in a form that does not depend on the solid, but they have not yet been reread as applied to this solid.

## 11. What is trusted

To say that this proof draft is correct, the following must be correct.

1. The proofs of the lemmas and theorems of sections 2–8 (to be checked by a person).
2. That `python/durer/certify.py` computes (C1)–(C4) and the conditions of Lemma 7 correctly (about 500 lines, integers and rationals only).
3. The computation of Theorem B: that TdZdd, `SpanningTree` and `UnfoldingFilter` of CountingNonoverlappingUnfoldings, and `BranchFilter` of this repository work correctly.
4. The reading of the original coordinates (`Coordinates.lean`); in the private working repository the tables of Barish's README were compared with it as well.

For 2 and 3, the following checks were made separately from the proof draft (none of them is part of it).

- **Exhaustive test on small caps** (`python -m durer.smalltest`): for the caps made of only the first 8, 10, 11 and 12 rows of the template (695, 10,882, 43,539 and 150,621 forests), all forests were enumerated.
  - The number of forests counted from the ZDD agreed with the matrix-tree theorem.
  - The forests that `BranchFilter` keeps and the forests that it removes agreed completely, for 3000 random filters, with the result of computing the condition directly from the forest.
  - When all of them were actually unfolded, there were 508, 9,084, 38,547 and 138,483 overlapping forests. What remained after all overlapping paths were found and removed coincided exactly with the non-overlapping forests (187, 1,798, 4,992 and 12,138).
  - The forests removed by the clauses (seeds and leaves) that passed the certificate all actually overlapped (the number of non-overlapping forests removed was 0).
- **Control**: when 3000 leaves that the first-order test decided as "no overlap" and 1350 leaves that it could not decide were given to the certificate, 0 passed.
- **Comparison with actual unfoldings** (`python -m durer.certify_selftest`): for pairs of faces sharing a vertex or an edge in random forests, the path on the tree was given to the certificate as a seed (cell 0 and cell 2, 2 forests each, 4,844 pairs in total). Of the 3,832 pairs that do not actually overlap, the certificate passed 0. Of the 1,012 pairs that overlap, the certificate passed 967.
- **Numerical check at fixed s** ([solid.md](solid.md), section 5): for the 4 cells × s = 2^-128, 2^-256, 2^-1024, 2^-32768, the same seeds and leaves left 0 remaining; the seed paths were checked with interval arithmetic and the leaves on sampled forests.
- **Numerical comparison for Lemma 4** (`python -m durer.identity_selftest`): for 8,246 combinations of a vertex v and faces A, B in random forests (cells 0, 1 and 3), U_B(P_v) − U_A(P_v) measured by actually unfolding and the right-hand side Σ(e^{−iκ_u} − 1)E_u were computed with 600 digits. The relative difference was at most 10^-404. A first-order approximation would leave a difference of about 10^-85, so the two agree as an identity.
- **Numerical comparison for Lemmas 2 and 5**: the formula for the angle deficit agreed at 120 digits. The difference between the first-order term and the actual unfolding was 2^(−28.4 − 2K) in relative terms (s = 2^-K).
- **Sampling of the cover** (`python -m durer.cover_selftest`): 2000 forests were drawn uniformly from the forests that remain after removal by the seeds (5.7 × 10^28 forests) and were examined directly from the forest, without using the code of the ZDD filters. All 2000 were rim-rooted forests, satisfied the condition of no seed, and satisfied the condition of some leaf.
- **Review by another agent** (2026-11-28): this document and `certify.py` were given to another AI agent to read, without giving it any preconception. No error was found in Lemmas 2–7, Theorem A or the checker. The gaps that were pointed out (the absence of Lemma 0, the explanation of the sign in Lemma 2, that the glued edges form a spanning tree for an arbitrary forest, the wording of the condition of a leaf, the implicit assumptions of the ZDD filters, and points in the chain of computation that had not been checked) were fixed in this version. This does not replace a check by a person.

## 12. Relation to Barish's proof

According to Barish's README, his proof turns the first-order test (an edge test for each cut and a vertex test at r) into integer inequalities and replays a SAT refutation (LRAT) in Lean. Ours starts from the same coordinates and takes a different route in the following points.

- The whole set of forests is counted with a ZDD, not with SAT, and is covered by clauses.
- The clauses are short overlapping paths (seeds) and a case split on whether the heavy vertices are enclosed (leaves).
- The error estimate rests on an identity for the unfolding (Lemma 4) and a coarse upper bound (Lemma 5).
- The range is 0 < s ≤ 2^-128, which contains his 0 < s ≤ 2^-32768.

We have not looked at the contents of his proof (the inequalities or the list of clauses), so we do not know how far the same tests are used.
