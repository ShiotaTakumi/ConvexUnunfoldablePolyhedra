// ============================================================================
// unfold.hpp: placing faces of a path in the plane and testing two placed faces for
// overlapping interiors (shared by mope_search and survivor_loop).
//
// Call set_precision(P) once, before creating any multiprecision number.
// ============================================================================
#pragma once

#include <algorithm>
#include <cmath>
#include <cstdlib>

#include "geometry.hpp"

struct Placed {
    int face;
    int edge_in;  // edge glued to the previous face (-1 for the base face)
    C alpha, beta;
    C img[3];
    double x[3], y[3];
};

enum class Verdict { No, Yes, Ambiguous };

inline long g_prec = 0;
inline long g_tol_exp = 0;  // tolerance factor 2^g_tol_exp on positions

// Double-precision test with a safe margin. Returns No/Yes when certain, Ambiguous otherwise.
// The double coordinates carry an absolute error of at most delta = 2^-52 * M, where M bounds
// the coordinates involved; eps bounds the resulting error of each orientation value, including
// the case where two points are too close to be told apart in double (then eps stays positive and
// the test defers to the multiprecision one).
inline Verdict overlap_double(const Placed& A, const Placed& B) {
    double M = 1.0;
    for (int j = 0; j < 3; ++j) {
        M = std::max({M, std::fabs(A.x[j]), std::fabs(A.y[j]), std::fabs(B.x[j]), std::fabs(B.y[j])});
    }
    const double delta = std::ldexp(M, -52);
    bool all_lines_cut = true;
    for (int side = 0; side < 2; ++side) {
        const Placed& X = side == 0 ? A : B;
        const Placed& Y = side == 0 ? B : A;
        for (int k = 0; k < 3; ++k) {
            const double px = X.x[k], py = X.y[k];
            const double qx = X.x[(k + 1) % 3], qy = X.y[(k + 1) % 3];
            const double ux = qx - px, uy = qy - py;
            const double lu = std::fabs(ux) + std::fabs(uy);
            bool all_neg = true, any_pos = false;
            for (int j = 0; j < 3; ++j) {
                const double wx = Y.x[j] - px, wy = Y.y[j] - py;
                const double lw = std::fabs(wx) + std::fabs(wy);
                const double v = ux * wy - uy * wx;
                const double eps = 8.0 * delta * (lu + lw) + 64.0 * delta * delta + std::ldexp(lu * lw, -50);
                if (!(v < -eps)) all_neg = false;
                if (v > eps) any_pos = true;
            }
            if (all_neg) return Verdict::No;
            if (!any_pos) all_lines_cut = false;
        }
    }
    return all_lines_cut ? Verdict::Yes : Verdict::Ambiguous;
}

inline double log2_abs_r(const R& x) {
    if (x.is_zero()) return -INFINITY;
    long e;
    double m = mpfr_get_d_2exp(&e, x.v, MPFR_RNDN);
    return std::log2(std::fabs(m)) + (double)e;
}

// Multiprecision test. A value v = orient(p, q, b) is trusted when
//   |v| > 2^(g_tol_exp + 1) * (|q - p|_1 + |b - p|_1) + 2^(2 g_tol_exp),
// with all differences taken in multiprecision (positions are trusted to 2^g_tol_exp), or when b
// is exactly the same image as p or q (an image shared along a fan, where the true value is 0).
inline Verdict overlap_mp(const Placed& A, const Placed& B, double* depth_log2) {
    bool all_lines_cut = true;
    double min_depth = INFINITY;
    R floor_tol(1);
    mpfr_mul_2si(floor_tol.v, floor_tol.v, 2 * g_tol_exp, MPFR_RNDU);
    for (int side = 0; side < 2; ++side) {
        const Placed& X = side == 0 ? A : B;
        const Placed& Y = side == 0 ? B : A;
        for (int k = 0; k < 3; ++k) {
            const C& p = X.img[k];
            const C& q = X.img[(k + 1) % 3];
            const C du = q - p;
            const R lu = abs(du.re) + abs(du.im);
            bool all_neg_sure = true, any_pos_sure = false;
            double best = -INFINITY;
            for (int j = 0; j < 3; ++j) {
                const C& b = Y.img[j];
                if (b == p || b == q) continue;  // value exactly 0
                const C dw = b - p;
                R v = du.re * dw.im - du.im * dw.re;
                R tol = mul2(lu + abs(dw.re) + abs(dw.im), g_tol_exp + 1) + floor_tol;
                const bool sure = mpfr_cmpabs(v.v, tol.v) > 0;
                if (!(sure && v.sgn() < 0)) all_neg_sure = false;
                if (sure && v.sgn() > 0) {
                    any_pos_sure = true;
                    // penetration of b across the line, in units of length: v / |q - p|_1
                    const double val = log2_abs_r(v) - log2_abs_r(lu);
                    if (val > best) best = val;
                }
            }
            if (all_neg_sure) return Verdict::No;
            if (!any_pos_sure) {
                all_lines_cut = false;
            } else if (best < min_depth) {
                min_depth = best;
            }
        }
    }
    if (all_lines_cut) {
        if (depth_log2) *depth_log2 = min_depth;
        return Verdict::Yes;
    }
    return Verdict::Ambiguous;
}

inline Verdict overlap(const Placed& A, const Placed& B, double* depth_log2) {
    Verdict v = overlap_double(A, B);
    if (v == Verdict::No) return v;
    return overlap_mp(A, B, depth_log2);
}

// Place face g = the neighbor of the placed face f across f's slot k (the shared edge stays glued).
inline void place_next(const Cap& cap, const Placed& f, int k, Placed& g) {
    const Transition& t = cap.F[f.face].tr[k];
    const FaceFrame& G = cap.F[t.g];
    g.face = t.g;
    g.edge_in = t.edge;
    g.alpha = f.alpha * t.c;
    g.beta = f.alpha * t.d + f.beta;
    g.img[t.gu] = f.img[k];
    g.img[t.gv] = f.img[(k + 1) % 3];
    g.img[t.gw] = g.alpha * G.z[t.gw] + g.beta;
    for (int j = 0; j < 3; ++j) {
        g.x[j] = g.img[j].re.d();
        g.y[j] = g.img[j].im.d();
    }
}

// Place face f0 in its own local frame.
inline void place_base(const Cap& cap, int f0, Placed& b) {
    b.face = f0;
    b.edge_in = -1;
    b.alpha = C(R(1), R(0));
    b.beta = C(R(0), R(0));
    for (int j = 0; j < 3; ++j) {
        b.img[j] = cap.F[f0].z[j];
        b.x[j] = b.img[j].re.d();
        b.y[j] = b.img[j].im.d();
    }
}

inline void set_precision(long prec) {
    g_prec = prec;
    g_tol_exp = -prec + 32;
    mpfr_set_default_prec(prec);
}
