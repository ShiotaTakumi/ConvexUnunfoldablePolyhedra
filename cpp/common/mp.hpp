// ============================================================================
// mp.hpp: a small RAII wrapper around MPFR numbers and complex numbers.
//
// The precision is global: call mpfr_set_default_prec() before creating any R.
// All operations round to nearest.
// ============================================================================
#pragma once

#include <mpfr.h>

#include <climits>
#include <stdexcept>
#include <string>
#include <utility>

class R {
public:
    mpfr_t v;

    R() { mpfr_init(v); mpfr_set_zero(v, 1); }
    explicit R(long x) { mpfr_init(v); mpfr_set_si(v, x, MPFR_RNDN); }
    R(const R& o) { mpfr_init(v); mpfr_set(v, o.v, MPFR_RNDN); }
    R(R&& o) noexcept { mpfr_init(v); mpfr_swap(v, o.v); }
    R& operator=(const R& o) {
        if (this != &o) mpfr_set(v, o.v, MPFR_RNDN);
        return *this;
    }
    R& operator=(R&& o) noexcept {
        mpfr_swap(v, o.v);
        return *this;
    }
    ~R() { mpfr_clear(v); }

    // value = (integer written in hexadecimal) * 2^exp2; exact if the precision is large enough.
    static R from_hex(const std::string& hex, long exp2, bool negate = false) {
        R r;
        if (mpfr_set_str(r.v, hex.c_str(), 16, MPFR_RNDN) != 0) throw std::runtime_error("bad hex " + hex);
        mpfr_mul_2si(r.v, r.v, exp2, MPFR_RNDN);
        if (negate) mpfr_neg(r.v, r.v, MPFR_RNDN);
        return r;
    }

    double d() const { return mpfr_get_d(v, MPFR_RNDN); }
    int sgn() const { return mpfr_sgn(v); }
    bool is_zero() const { return mpfr_zero_p(v) != 0; }
    long exp2() const { return mpfr_zero_p(v) ? LONG_MIN : mpfr_get_exp(v); }  // |x| in [2^(e-1), 2^e)
};

inline R operator+(const R& a, const R& b) { R r; mpfr_add(r.v, a.v, b.v, MPFR_RNDN); return r; }
inline R operator-(const R& a, const R& b) { R r; mpfr_sub(r.v, a.v, b.v, MPFR_RNDN); return r; }
inline R operator*(const R& a, const R& b) { R r; mpfr_mul(r.v, a.v, b.v, MPFR_RNDN); return r; }
inline R operator/(const R& a, const R& b) { R r; mpfr_div(r.v, a.v, b.v, MPFR_RNDN); return r; }
inline R operator-(const R& a) { R r; mpfr_neg(r.v, a.v, MPFR_RNDN); return r; }
inline R sqrt(const R& a) { R r; mpfr_sqrt(r.v, a.v, MPFR_RNDN); return r; }
inline R abs(const R& a) { R r; mpfr_abs(r.v, a.v, MPFR_RNDN); return r; }
inline R atan2(const R& y, const R& x) { R r; mpfr_atan2(r.v, y.v, x.v, MPFR_RNDN); return r; }
inline R acos(const R& a) { R r; mpfr_acos(r.v, a.v, MPFR_RNDN); return r; }
inline R mul2(const R& a, long e) { R r; mpfr_mul_2si(r.v, a.v, e, MPFR_RNDN); return r; }
inline R pi() { R r; mpfr_const_pi(r.v, MPFR_RNDN); return r; }
inline bool operator<(const R& a, const R& b) { return mpfr_less_p(a.v, b.v) != 0; }
inline bool operator<=(const R& a, const R& b) { return mpfr_lessequal_p(a.v, b.v) != 0; }
inline bool operator>(const R& a, const R& b) { return mpfr_greater_p(a.v, b.v) != 0; }
inline bool operator==(const R& a, const R& b) { return mpfr_equal_p(a.v, b.v) != 0; }

struct C {
    R re, im;
    C() = default;
    C(R a, R b) : re(std::move(a)), im(std::move(b)) {}
};
inline C operator+(const C& a, const C& b) { return C(a.re + b.re, a.im + b.im); }
inline C operator-(const C& a, const C& b) { return C(a.re - b.re, a.im - b.im); }
inline C operator*(const C& a, const C& b) {
    return C(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re);
}
inline C conj(const C& a) { return C(a.re, -a.im); }
inline C scale(const C& a, const R& s) { return C(a.re * s, a.im * s); }
inline bool operator==(const C& a, const C& b) { return a.re == b.re && a.im == b.im; }

struct V3 {
    R x, y, z;
};
inline V3 operator-(const V3& a, const V3& b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline R dot(const V3& a, const V3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(const V3& a, const V3& b) {
    return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
inline V3 scale(const V3& a, const R& s) { return {a.x * s, a.y * s, a.z * s}; }
