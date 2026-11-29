// fo_frame: the frame game (python/durer/frame.py) with a search over the frame.
//
// The frame of a cap (frame and sealing vertices) is a small stacked cap. Its geometry is
// computed with MPFR, so that vertices nested at very different scales are handled; the tables
// handed to the search (unit rays, c_u (P_u - P_v)) are doubles. A rooted forest of the frame is
// alive if it has no first-order overlap and no dead detector; a design has the property when no
// forest is alive. This is a model of the full cap: a design found here has to be built with
// durer.gadget and decided by fo_zdd.
//
//   fo_frame eval FILE
//   fo_frame search FILE --seed S [--iters I] [--seconds T] [--out DIR]
//
// File format (one item per line):
//   P name base dx dy rho          vertex at P[base] + (dx, dy)   (base -1: absolute position)
//   S name v T w alpha gamma rho   sealing vertex v + alpha (T - v) + gamma (w - v)
//   D v toward opener              detector watching v in the direction of `toward`;
//                                  opened when the parent of v is `opener` (-1: never)
// Vertices are numbered in the order of the file, after the rim corners 0 = (0,0), 1 = (1,0),
// 2 = (0,1), and are stacked in that order; rho is the prominence as a fraction of the largest
// one that keeps the cap convex (the first vertex has height 1).
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <string>
#include <vector>

#include "mp.hpp"

static const int MAXN = 40;
static const int MAXD = 40;

struct VSpec {
    std::string name;
    int kind = 0;  // 0: offset from a base vertex, 1: sealing vertex
    int base = -1;
    R dx, dy;
    int v = 0, T = 0, w = 0;
    double alpha = 0, gamma = 0;
    double rho = 0.5;
};

struct Det {
    int v, toward, opener;
};

struct Design {
    std::vector<VSpec> vs;  // interior vertices 3, 4, ...
    std::vector<Det> dets;
};

static R rd(double x) {
    R r;
    mpfr_set_d(r.v, x, MPFR_RNDN);
    return r;
}

static R rs(const std::string& s) {
    R r;
    if (mpfr_set_str(r.v, s.c_str(), 10, MPFR_RNDN) != 0) throw std::runtime_error("bad number " + s);
    return r;
}

static std::string str(const R& x) {
    char buf[128];
    mpfr_snprintf(buf, sizeof buf, "%.50Re", x.v);
    return buf;
}

struct Geo {
    int n = 0;
    std::vector<R> X, Y, H;
    std::vector<std::array<int, 3>> faces;
    int deg[MAXN];
    int nb[MAXN][MAXD];
    double rx[MAXN][MAXD], ry[MAXN][MAXD];
    double wx[MAXN][MAXN], wy[MAXN][MAXN];  // c_u (P_u - P_v)
    double dx[MAXN][MAXN], dy[MAXN][MAXN];  // P_u - P_v, scaled per v
    uint64_t adj[MAXN];

    R orient(int a, int b, const R& px, const R& py) const {
        return (X[b] - X[a]) * (py - Y[a]) - (Y[b] - Y[a]) * (px - X[a]);
    }
    R orient3(int a, int b, int c) const { return orient(a, b, X[c], Y[c]); }
    R roof(const std::array<int, 3>& f, const R& px, const R& py) const {
        R det = orient3(f[0], f[1], f[2]);
        R lb = ((px - X[f[0]]) * (Y[f[2]] - Y[f[0]]) - (py - Y[f[0]]) * (X[f[2]] - X[f[0]])) / det;
        R lc = orient(f[0], f[1], px, py) / det;
        R la = R(1) - lb - lc;
        return la * H[f[0]] + lb * H[f[1]] + lc * H[f[2]];
    }

    bool build(const Design& d);
};

bool Geo::build(const Design& d) {
    n = 3 + (int)d.vs.size();
    if (n > MAXN) return false;
    X.assign(n, R());
    Y.assign(n, R());
    H.assign(n, R());
    X[1] = R(1);
    Y[2] = R(1);
    faces.clear();
    faces.push_back({0, 1, 2});
    const R zero;
    for (int k = 3; k < n; ++k) {
        const VSpec& s = d.vs[k - 3];
        R px, py;
        if (s.kind == 0) {
            if (s.base >= k) return false;
            px = (s.base >= 0 ? X[s.base] : zero) + s.dx;
            py = (s.base >= 0 ? Y[s.base] : zero) + s.dy;
        } else {
            if (s.v >= k || s.T >= k || s.w >= k) return false;
            R a = rd(s.alpha), g = rd(s.gamma);
            px = X[s.v] + a * (X[s.T] - X[s.v]) + g * (X[s.w] - X[s.v]);
            py = Y[s.v] + a * (Y[s.T] - Y[s.v]) + g * (Y[s.w] - Y[s.v]);
        }
        int fi = -1;
        for (size_t i = 0; i < faces.size(); ++i) {
            const auto& f = faces[i];
            if (orient(f[0], f[1], px, py) > zero && orient(f[1], f[2], px, py) > zero && orient(f[2], f[0], px, py) > zero) {
                fi = (int)i;
                break;
            }
        }
        if (fi < 0) return false;
        const std::array<int, 3> f = faces[fi];
        R base = roof(f, px, py);
        bool have = false;
        R tmax;
        for (int e = 0; e < 3; ++e) {
            int a = f[e], b = f[(e + 1) % 3];
            for (size_t i = 0; i < faces.size(); ++i) {
                if ((int)i == fi) continue;
                const auto& g = faces[i];
                int dd = -1, cnt = 0;
                for (int q = 0; q < 3; ++q) {
                    if (g[q] == a || g[q] == b) ++cnt;
                    else dd = g[q];
                }
                if (cnt != 2) continue;
                R drop = roof(f, X[dd], Y[dd]) - H[dd];
                R bound = drop * orient(a, b, px, py) / (zero - orient3(a, b, dd));
                if (!(bound > zero)) return false;
                if (!have || bound < tmax) tmax = bound, have = true;
            }
        }
        X[k] = px;
        Y[k] = py;
        H[k] = have ? base + rd(s.rho) * tmax : R(1);
        faces[fi] = {f[0], f[1], k};
        faces.push_back({f[1], f[2], k});
        faces.push_back({f[2], f[0], k});
    }
    // fans
    static thread_local int nxt[MAXN][MAXN];
    static thread_local bool isend[MAXN][MAXN];
    int cnt[MAXN];
    for (int v = 0; v < n; ++v) {
        cnt[v] = 0;
        adj[v] = 0;
        for (int p = 0; p < n; ++p) nxt[v][p] = -1, isend[v][p] = false;
    }
    for (const auto& f : faces)
        for (int k = 0; k < 3; ++k) {
            int v = f[k], p = f[(k + 1) % 3], q = f[(k + 2) % 3];
            if (nxt[v][p] >= 0) return false;
            nxt[v][p] = q;
            isend[v][q] = true;
            ++cnt[v];
            adj[v] |= (1ull << p) | (1ull << q);
        }
    for (int v = 0; v < n; ++v) {
        int start = -1;
        for (int p = 0; p < n; ++p)
            if (nxt[v][p] >= 0 && !isend[v][p]) start = p;
        int dgr = 0;
        if (v < 3) {
            if (start < 0) return false;
            int p = start;
            nb[v][dgr++] = p;
            while (nxt[v][p] >= 0) {
                p = nxt[v][p];
                if (dgr >= MAXD) return false;
                nb[v][dgr++] = p;
            }
        } else {
            int p0 = 0;
            while (nxt[v][p0] < 0) ++p0;
            int p = p0;
            do {
                if (dgr >= MAXD) return false;
                nb[v][dgr++] = p;
                p = nxt[v][p];
            } while (p != p0);
        }
        deg[v] = dgr;
        for (int k = 0; k < dgr; ++k) {
            R ex = X[nb[v][k]] - X[v], ey = Y[nb[v][k]] - Y[v];
            R l = sqrt(ex * ex + ey * ey);
            rx[v][k] = (ex / l).d();
            ry[v][k] = (ey / l).d();
        }
    }
    // curvature and the tables
    std::vector<R> c(n);
    R cmax;
    for (int v = 3; v < n; ++v) {
        int dgr = deg[v];
        std::vector<R> gx(dgr), gy(dgr);
        for (int k = 0; k < dgr; ++k) {
            int b = nb[v][k], cc = nb[v][(k + 1) % dgr];
            R ux = X[b] - X[v], uy = Y[b] - Y[v], uz = H[b] - H[v];
            R vx = X[cc] - X[v], vy = Y[cc] - Y[v], vz = H[cc] - H[v];
            R det = ux * vy - uy * vx;
            gx[k] = (uz * vy - uy * vz) / det;
            gy[k] = (ux * vz - uz * vx) / det;
        }
        R twice;
        for (int k = 0; k < dgr; ++k) {
            int k1 = (k + 1) % dgr;
            twice = twice + gx[k] * gy[k1] - gy[k] * gx[k1];
        }
        c[v] = abs(twice);
        if (!(c[v] > zero)) return false;
        if (c[v] > cmax) cmax = c[v];
    }
    for (int v = 0; v < n; ++v) {
        R scale;
        for (int u = 0; u < n; ++u) {
            R a = abs(X[u] - X[v]), b = abs(Y[u] - Y[v]);
            if (a > scale) scale = a;
            if (b > scale) scale = b;
        }
        for (int u = 0; u < n; ++u) {
            R ex = X[u] - X[v], ey = Y[u] - Y[v];
            dx[v][u] = (ex / scale).d();
            dy[v][u] = (ey / scale).d();
            wx[v][u] = u >= 3 ? (c[u] / cmax * ex).d() : 0.0;
            wy[v][u] = u >= 3 ? (c[u] / cmax * ey).d() : 0.0;
        }
    }
    return true;
}

struct Searcher {
    const Geo& t;
    const std::vector<Det>& dets;
    long long node_limit, count_limit;
    long long count = 0, nodes = 0;
    bool stopped = false, aborted = false;
    int parent[MAXN];
    uint64_t closedmask = 0, assigned = 0, all = 0;
    int nch[MAXN];
    int ch[MAXN][MAXD];
    uint64_t sub[MAXN];
    int stk[4 * MAXN];
    int sp = 0;
    std::vector<std::vector<int>>* collect = nullptr;

    Searcher(const Geo& g, const std::vector<Det>& d, long long nl, long long cl)
        : t(g), dets(d), node_limit(nl), count_limit(cl) {
        all = (1ull << t.n) - 1;
    }

    bool overlap_at(int v) const {
        const int m = t.deg[v], d = m;
        int k0 = 0;
        while (t.nb[v][k0] != parent[v]) ++k0;
        double ux[MAXD + 1], uy[MAXD + 1], tx[MAXD + 1], ty[MAXD + 1];
        int nk[MAXD + 1];
        tx[0] = ty[0] = 0;
        nk[0] = 0;
        for (int k = 0; k <= d; ++k) {
            int idx = (k0 + k) % m;
            ux[k] = t.rx[v][idx];
            uy[k] = t.ry[v][idx];
            if (k == 0) continue;
            tx[k] = tx[k - 1], ty[k] = ty[k - 1], nk[k] = nk[k - 1];
            int q = t.nb[v][idx];
            if (k < d && parent[q] == v) {
                double sx = 0, sy = 0;
                for (uint64_t s = sub[q]; s; s &= s - 1) {
                    int u = __builtin_ctzll(s);
                    sx += t.wx[v][u];
                    sy += t.wy[v][u];
                }
                tx[k] += sx, ty[k] += sy, ++nk[k];
            }
        }
        if (nk[d] == 0) return false;
        for (int i = 0; i < d; ++i)
            for (int j = i + 1; j < d; ++j) {
                if (nk[j] == nk[i]) continue;
                double ddx = tx[j] - tx[i], ddy = ty[j] - ty[i];
                double vx = -ddy, vy = ddx;
                if (vx == 0 && vy == 0) continue;
                const double g[4][2] = {{ux[i], uy[i]}, {ux[i + 1], uy[i + 1]}, {-ux[j], -uy[j]}, {-ux[j + 1], -uy[j + 1]}};
                for (int a = 0; a < 4; ++a) {
                    if (!(g[a][0] * vy - g[a][1] * vx > 0)) continue;
                    for (int b = 0; b < 4; ++b) {
                        if (b == a) continue;
                        if (a + b == 3 && a * b == 2 && j == i + 1) continue;
                        if (a + b == 3 && a * b == 0 && i == 0 && j == d - 1) continue;
                        if (vx * g[b][1] - vy * g[b][0] > 0 && g[a][0] * g[b][1] - g[a][1] * g[b][0] > 0) return true;
                    }
                }
            }
        return false;
    }

    bool detector_dead(int v) const {
        double cx[2 * MAXN], cy[2 * MAXN];
        int nc = 0;
        cx[nc] = t.dx[v][parent[v]];
        cy[nc++] = t.dy[v][parent[v]];
        for (int i = 0; i < nch[v]; ++i) {
            cx[nc] = t.dx[v][ch[v][i]];
            cy[nc++] = t.dy[v][ch[v][i]];
        }
        for (const Det& d : dets) {
            if (d.v != v) continue;
            if (d.opener >= 0 && parent[v] == d.opener) continue;
            double gx = t.dx[v][d.toward], gy = t.dy[v][d.toward];
            bool left = true, right = true;
            for (int i = 0; i < nc && (left || right); ++i) {
                double cr = gx * cy[i] - gy * cx[i], dt = gx * cx[i] + gy * cy[i];
                if (!(cr > 0 && dt > 0)) left = false;
                if (!(cr < 0 && dt > 0)) right = false;
            }
            if (left || right) return true;
            cx[nc] = gx;
            cy[nc++] = gy;
        }
        return false;
    }

    bool reachable() const {
        uint64_t un = all & ~assigned;
        if (!un) return true;
        uint64_t frontier = assigned & ~closedmask, seen = 0;
        while (frontier) {
            int w = __builtin_ctzll(frontier);
            frontier &= frontier - 1;
            uint64_t nw = t.adj[w] & un & ~seen;
            seen |= nw;
            frontier |= nw;
        }
        return seen == un;
    }

    void rec() {
        if (stopped) return;
        if (++nodes > node_limit) {
            stopped = aborted = true;
            return;
        }
        if (sp == 0) {
            ++count;
            if (collect && (long long)collect->size() < 64) collect->push_back(std::vector<int>(parent, parent + t.n));
            if (count >= count_limit) stopped = true;
            return;
        }
        int item = stk[--sp];
        int v = item >> 1;
        if (item & 1) {
            uint64_t s = (v >= 3) ? (1ull << v) : 0;
            for (int i = 0; i < nch[v]; ++i) s |= sub[ch[v][i]];
            sub[v] = s;
            if (v < 3 || (!overlap_at(v) && !detector_dead(v))) rec();
            stk[sp++] = item;
            return;
        }
        int cand[MAXD], nc = 0;
        for (int k = 0; k < t.deg[v]; ++k) {
            int q = t.nb[v][k];
            if (parent[q] == -1) cand[nc++] = q;
        }
        closedmask |= 1ull << v;
        for (uint32_t mask = 0; mask < (1u << nc); ++mask) {
            nch[v] = 0;
            for (int i = 0; i < nc; ++i)
                if (mask >> i & 1) {
                    parent[cand[i]] = v;
                    ch[v][nch[v]++] = cand[i];
                    assigned |= 1ull << cand[i];
                }
            if (reachable()) {
                int save = sp;
                stk[sp++] = v * 2 + 1;
                for (int i = nch[v] - 1; i >= 0; --i) stk[sp++] = ch[v][i] * 2;
                rec();
                sp = save;
            }
            for (int i = 0; i < nch[v]; ++i) {
                parent[ch[v][i]] = -1;
                assigned &= ~(1ull << ch[v][i]);
            }
            if (stopped) break;
        }
        nch[v] = 0;
        closedmask &= ~(1ull << v);
        stk[sp++] = item;
    }

    void run() {
        for (int v = 0; v < t.n; ++v) {
            parent[v] = (v < 3) ? -2 : -1;
            nch[v] = 0;
        }
        assigned = 7;
        closedmask = 0;
        sp = 0;
        stk[sp++] = 2 * 2;
        stk[sp++] = 1 * 2;
        stk[sp++] = 0 * 2;
        rec();
    }
};

static bool read_design(const std::string& path, Design& d, std::vector<std::string>* names = nullptr) {
    std::ifstream in(path);
    if (!in) return false;
    std::string line;
    while (std::getline(in, line)) {
        std::istringstream ss(line);
        std::string tag;
        if (!(ss >> tag)) continue;
        if (tag == "P") {
            VSpec s;
            std::string sx, sy;
            ss >> s.name >> s.base >> sx >> sy >> s.rho;
            s.kind = 0;
            s.dx = rs(sx);
            s.dy = rs(sy);
            d.vs.push_back(s);
        } else if (tag == "S") {
            VSpec s;
            ss >> s.name >> s.v >> s.T >> s.w >> s.alpha >> s.gamma >> s.rho;
            s.kind = 1;
            d.vs.push_back(s);
        } else if (tag == "D") {
            Det x;
            ss >> x.v >> x.toward >> x.opener;
            d.dets.push_back(x);
        }
    }
    return !d.vs.empty();
}

static void write_design(const std::string& path, const Design& d, long long alive) {
    FILE* f = std::fopen(path.c_str(), "w");
    if (!f) return;
    std::fprintf(f, "# alive=%lld\n", alive);
    for (const VSpec& s : d.vs) {
        if (s.kind == 0)
            std::fprintf(f, "P %s %d %s %s %.17g\n", s.name.c_str(), s.base, str(s.dx).c_str(), str(s.dy).c_str(), s.rho);
        else
            std::fprintf(f, "S %s %d %d %d %.17g %.17g %.17g\n", s.name.c_str(), s.v, s.T, s.w, s.alpha, s.gamma, s.rho);
    }
    for (const Det& x : d.dets) std::fprintf(f, "D %d %d %d\n", x.v, x.toward, x.opener);
    std::fclose(f);
}

static bool adjacent(const Geo& g, const std::vector<Det>& dets) {
    for (const Det& d : dets)
        if (!(g.adj[d.v] >> d.toward & 1)) return false;
    return true;
}

static long long alive(const Geo& g, const std::vector<Det>& dets, long long node_limit, long long count_limit,
                       bool* complete, long long* nodes = nullptr, std::vector<std::vector<int>>* collect = nullptr) {
    Searcher se(g, dets, node_limit, count_limit);
    se.collect = collect;
    se.run();
    *complete = !se.stopped;
    if (nodes) *nodes = se.nodes;
    return se.count;
}

int main(int argc, char** argv) {
    if (argc < 3) {
        std::fprintf(stderr, "usage: fo_frame eval FILE | search FILE --seed S [--iters I] [--seconds T] [--out DIR]\n");
        return 2;
    }
    mpfr_set_default_prec(320);
    std::string cmd = argv[1], file = argv[2], out_dir = ".", tag = "frame";
    long long node_limit = 400000000, iters = 1000000000;
    int seed = 1;
    double seconds = 1e18;
    bool frozen_frame = false;
    for (int i = 3; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--seed") seed = std::stoi(argv[++i]);
        else if (a == "--iters") iters = std::stoll(argv[++i]);
        else if (a == "--seconds") seconds = std::stod(argv[++i]);
        else if (a == "--out") out_dir = argv[++i];
        else if (a == "--tag") tag = argv[++i];
        else if (a == "--node-limit") node_limit = std::stoll(argv[++i]);
        else if (a == "--seal-only") frozen_frame = true;
    }
    Design d;
    if (!read_design(file, d)) {
        std::fprintf(stderr, "cannot read %s\n", file.c_str());
        return 1;
    }
    Geo g;
    if (!g.build(d)) {
        std::printf("{\"valid\": false}\n");
        return 1;
    }
    bool complete = false;
    if (cmd == "eval") {
        std::vector<Det> none;
        long long nodes = 0;
        std::vector<std::vector<int>> some;
        long long plain = alive(g, none, node_limit, (long long)4e18, &complete);
        bool c2 = false;
        long long a = alive(g, d.dets, node_limit, (long long)4e18, &c2, &nodes, &some);
        std::printf("{\"valid\": true, \"interior\": %d, \"nonoverlapping\": %lld, \"detectors\": %d, \"adjacent\": %s, "
                    "\"alive\": %lld, \"complete\": %s, \"nodes\": %lld, \"examples\": [",
                    g.n - 3, plain, (int)d.dets.size(), adjacent(g, d.dets) ? "true" : "false", a,
                    (complete && c2) ? "true" : "false", nodes);
        for (size_t i = 0; i < some.size() && i < 8; ++i) {
            std::printf("%s[", i ? ", " : "");
            for (int v = 0; v < g.n; ++v) std::printf("%s%d", v ? ", " : "", some[i][v]);
            std::printf("]");
        }
        std::printf("]}\n");
        return 0;
    }
    if (!adjacent(g, d.dets)) {
        std::fprintf(stderr, "a detector is not on an edge\n");
        return 1;
    }
    std::mt19937_64 rng((uint64_t)seed * 7919ull + 11);
    auto uni = [&]() { return std::uniform_real_distribution<double>(0, 1)(rng); };
    auto gauss = [&]() { return std::normal_distribution<double>(0, 1)(rng); };
    long long best = alive(g, d.dets, node_limit, (long long)4e18, &complete);
    auto t0 = std::chrono::steady_clock::now();
    auto elapsed = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
    std::printf("start interior=%d detectors=%d alive=%lld complete=%d\n", g.n - 3, (int)d.dets.size(), best, (int)complete);
    std::fflush(stdout);
    char name[512];
    std::snprintf(name, sizeof name, "%s/%s_s%d.txt", out_dir.c_str(), tag.c_str(), seed);
    long long accepted = 0;
    for (long long it = 1; it <= iters && elapsed() < seconds && best > 0; ++it) {
        Design c = d;
        int i = (int)(rng() % c.vs.size());
        VSpec& s = c.vs[i];
        if (frozen_frame && s.kind == 0) continue;
        double u = uni();
        if (u < 0.25) {
            s.rho = std::min(0.9, std::max(1e-9, s.rho * std::exp(gauss() * 0.7)));
        } else if (s.kind == 0) {
            double len = std::hypot(s.dx.d(), s.dy.d());
            double sc = len * std::pow(10.0, -3.0 * uni());
            if (uni() < 0.15) {  // turn the offset about the base
                double a = gauss() * std::pow(10.0, -2.0 * uni());
                R ca = rd(std::cos(a)), sa = rd(std::sin(a));
                R nx = ca * s.dx - sa * s.dy, ny = sa * s.dx + ca * s.dy;
                s.dx = nx, s.dy = ny;
            } else if (uni() < 0.2) {  // change its length
                R f = rd(std::exp(gauss() * 0.5));
                s.dx = s.dx * f, s.dy = s.dy * f;
            } else {
                s.dx = s.dx + rd(sc * gauss());
                s.dy = s.dy + rd(sc * gauss());
            }
        } else {
            if (uni() < 0.5) s.alpha = std::min(0.7, std::max(1e-12, s.alpha * std::exp(gauss() * 0.5)));
            else s.gamma = std::min(0.7, std::max(1e-15, s.gamma * std::exp(gauss() * 0.5)));
        }
        Geo gc;
        if (!gc.build(c) || !adjacent(gc, c.dets)) continue;
        long long a = alive(gc, c.dets, node_limit, best + 1, &complete);
        if (!complete) continue;
        if (a <= best) {
            ++accepted;
            bool better = a < best;
            d = c;
            best = a;
            if (better) {
                std::printf("it=%lld alive=%lld t=%.0fs\n", it, best, elapsed());
                std::fflush(stdout);
                write_design(name, d, best);
            }
        }
    }
    write_design(name, d, best);
    std::printf("end alive=%lld accepted=%lld t=%.0fs\n", best, accepted, elapsed());
    return 0;
}
