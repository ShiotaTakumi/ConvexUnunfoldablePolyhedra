// fo_search: look for small caps all of whose rooted forests overlap in the first-order model.
//
// A cap is a set of plan points (the rim corners are vertices 0, 1, 2) with a concave roof h; its
// faces are the upper convex hull of (x, y, h). In the limit of a strong squeeze the unfolding of
// a rooted forest is decided by the plan points and by the curvatures c_u (area of the polygon of
// face gradients around u); see python/durer/fo.py, which is the exact reference for the test
// used here. This program works in double precision: every candidate it reports must be checked
// again with `python -m durer.fo count --points FILE`.
//
//   fo_search eval FILE [--tol T]
//   fo_search search --interior N --seed S [--iters I] [--tol T] [--out DIR] [--init FILE]
//   fo_search frame FILE                     the frame game (python/durer/frame.py): alive forests
//   fo_search frame-search FILE --seed S [--iters I] [--seconds T] [--out DIR]
// In a frame file, lines "D v toward opener" after the vertices give the detectors.
//
// File format: one vertex per line, "x y h"; the first three lines are the rim corners.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <string>
#include <vector>

static const int MAXN = 40;

struct Cap {
    int n = 0;
    double x[MAXN], y[MAXN], h[MAXN];
    int nf = 0;
    int faces[2 * MAXN][3];
    int deg[MAXN];       // number of rays at v
    int nb[MAXN][MAXN];  // neighbours counterclockwise (rim corner: from one rim edge to the other)
    double rx[MAXN][MAXN], ry[MAXN][MAXN];
    double c[MAXN];
    uint64_t adj[MAXN];

    bool build();
    double roof(double px, double py) const;
    double forest_count() const;
};

bool Cap::build() {
    nf = 0;
    const int want = 2 * (n - 3) + 1;
    for (int a = 0; a < n; ++a)
        for (int b0 = a + 1; b0 < n; ++b0)
            for (int c0 = b0 + 1; c0 < n; ++c0) {
                int b = b0, cc = c0;
                double ux = x[b] - x[a], uy = y[b] - y[a], vx = x[cc] - x[a], vy = y[cc] - y[a];
                double o = ux * vy - uy * vx;
                if (o == 0) continue;
                if (o < 0) {
                    std::swap(b, cc);
                    std::swap(ux, vx);
                    std::swap(uy, vy);
                }
                double uz = h[b] - h[a], vz = h[cc] - h[a];
                double nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
                bool ok = true;
                for (int d = 0; d < n && ok; ++d) {
                    if (d == a || d == b || d == cc) continue;
                    double s = nx * (x[d] - x[a]) + ny * (y[d] - y[a]) + nz * (h[d] - h[a]);
                    if (s >= 0) ok = false;
                }
                if (!ok) continue;
                if (nf >= want) return false;
                faces[nf][0] = a;
                faces[nf][1] = b;
                faces[nf][2] = cc;
                ++nf;
            }
    if (nf != want) return false;
    static thread_local int nxt[MAXN][MAXN];
    static thread_local bool isend[MAXN][MAXN];
    int cnt[MAXN];
    for (int v = 0; v < n; ++v) {
        cnt[v] = 0;
        adj[v] = 0;
        for (int p = 0; p < n; ++p) {
            nxt[v][p] = -1;
            isend[v][p] = false;
        }
    }
    for (int f = 0; f < nf; ++f)
        for (int k = 0; k < 3; ++k) {
            int v = faces[f][k], p = faces[f][(k + 1) % 3], q = faces[f][(k + 2) % 3];
            if (nxt[v][p] >= 0) return false;
            nxt[v][p] = q;
            isend[v][q] = true;
            ++cnt[v];
            adj[v] |= (1ull << p) | (1ull << q);
        }
    for (int v = 0; v < n; ++v) {
        if (cnt[v] == 0) return false;
        int start = -1, nstart = 0;
        for (int p = 0; p < n; ++p)
            if (nxt[v][p] >= 0 && !isend[v][p]) {
                start = p;
                ++nstart;
            }
        int d = 0;
        if (v < 3) {
            if (nstart != 1) return false;
            int p = start;
            nb[v][d++] = p;
            while (nxt[v][p] >= 0) {
                p = nxt[v][p];
                if (d > cnt[v] + 1) return false;
                nb[v][d++] = p;
            }
            if (d != cnt[v] + 1) return false;
        } else {
            if (nstart != 0) return false;
            int p0 = 0;
            while (nxt[v][p0] < 0) ++p0;
            int p = p0;
            do {
                if (d > cnt[v]) return false;
                nb[v][d++] = p;
                p = nxt[v][p];
            } while (p != p0);
            if (d != cnt[v]) return false;
        }
        deg[v] = d;
        for (int k = 0; k < d; ++k) {
            double ex = x[nb[v][k]] - x[v], ey = y[nb[v][k]] - y[v];
            double l = std::hypot(ex, ey);
            if (l == 0) return false;
            rx[v][k] = ex / l;
            ry[v][k] = ey / l;
        }
    }
    // curvature: area of the polygon of the gradients of the faces around v
    double cmax = 0;
    for (int v = 0; v < 3; ++v) c[v] = 0;
    for (int v = 3; v < n; ++v) {
        int d = deg[v];
        double gx[MAXN], gy[MAXN];
        for (int k = 0; k < d; ++k) {
            int b = nb[v][k], cc = nb[v][(k + 1) % d];
            double ux = x[b] - x[v], uy = y[b] - y[v], uz = h[b] - h[v];
            double vx = x[cc] - x[v], vy = y[cc] - y[v], vz = h[cc] - h[v];
            double det = ux * vy - uy * vx;
            if (det <= 0) return false;
            gx[k] = (uz * vy - uy * vz) / det;
            gy[k] = (ux * vz - uz * vx) / det;
        }
        double twice = 0;
        int pos = 0, neg = 0;
        for (int k = 0; k < d; ++k) {
            int k1 = (k + 1) % d, k2 = (k + 2) % d;
            twice += gx[k] * gy[k1] - gy[k] * gx[k1];
            double t = (gx[k1] - gx[k]) * (gy[k2] - gy[k1]) - (gy[k1] - gy[k]) * (gx[k2] - gx[k1]);
            if (t > 0) ++pos;
            else if (t < 0) ++neg;
            else return false;
        }
        if (pos && neg) return false;
        c[v] = std::fabs(twice);
        if (!(c[v] > 0)) return false;
        cmax = std::max(cmax, c[v]);
    }
    for (int v = 3; v < n; ++v) c[v] /= cmax;
    return true;
}

double Cap::roof(double px, double py) const {
    double best = -1e300, val = 0;
    for (int f = 0; f < nf; ++f) {
        int a = faces[f][0], b = faces[f][1], cc = faces[f][2];
        double det = (x[b] - x[a]) * (y[cc] - y[a]) - (y[b] - y[a]) * (x[cc] - x[a]);
        double l1 = ((px - x[a]) * (y[cc] - y[a]) - (py - y[a]) * (x[cc] - x[a])) / det;
        double l2 = ((x[b] - x[a]) * (py - y[a]) - (y[b] - y[a]) * (px - x[a])) / det;
        double l0 = 1 - l1 - l2;
        double m = std::min(l0, std::min(l1, l2));
        if (m > best) {
            best = m;
            val = l0 * h[a] + l1 * h[b] + l2 * h[cc];
        }
    }
    return val;
}

double Cap::forest_count() const {
    int m = n - 3;
    if (m == 0) return 1;
    std::vector<std::vector<double>> L(m, std::vector<double>(m, 0.0));
    for (int v = 3; v < n; ++v)
        for (int k = 0; k < deg[v]; ++k) {
            int u = nb[v][k];
            L[v - 3][v - 3] += 1;
            if (u >= 3) L[v - 3][u - 3] -= 1;
        }
    double det = 1;
    for (int k = 0; k < m; ++k) {
        int p = k;
        for (int r = k + 1; r < m; ++r)
            if (std::fabs(L[r][k]) > std::fabs(L[p][k])) p = r;
        if (L[p][k] == 0) return 0;
        if (p != k) {
            std::swap(L[p], L[k]);
            det = -det;
        }
        det *= L[k][k];
        for (int r = k + 1; r < m; ++r) {
            double f = L[r][k] / L[k][k];
            for (int j = k; j < m; ++j) L[r][j] -= f * L[k][j];
        }
    }
    return std::fabs(det);
}

// A detector watches the vertex v in the direction of the vertex `toward`; it is opened when the
// parent of v is `opener` (python/durer/frame.py).
struct Det {
    int v, toward, opener;
};

struct Searcher {
    const Cap& cap;
    const std::vector<Det>* dets = nullptr;
    double tol;
    long long node_limit, count_limit;
    long long count = 0, nodes = 0;
    bool stopped = false, aborted = false;
    double slack = 0, min_mu = 2;
    int parent[MAXN];
    uint64_t closedmask = 0, assigned = 0;
    int nch[MAXN];
    int ch[MAXN][MAXN];
    double sD[MAXN], sX[MAXN], sY[MAXN];
    int stk[4 * MAXN];
    int sp = 0;
    bool minimize = false;  // branch and bound for the forest with the least margin
    std::vector<std::vector<int>>* collect = nullptr;

    Searcher(const Cap& c, double t, long long nl, long long cl) : cap(c), tol(t), node_limit(nl), count_limit(cl) {}

    // The largest margin by which a pair of faces at v is pushed into its cone (-2 if no pair).
    double margin_at(int v) const {
        const int m = cap.deg[v];
        const int d = (v < 3) ? m - 1 : m;
        int k0 = 0;
        if (v >= 3)
            while (cap.nb[v][k0] != parent[v]) ++k0;
        double ux[MAXN + 1], uy[MAXN + 1], tx[MAXN + 1], ty[MAXN + 1];
        int nk[MAXN + 1];
        tx[0] = ty[0] = 0;
        nk[0] = 0;
        for (int k = 0; k <= d; ++k) {
            int idx = (v >= 3) ? (k0 + k) % m : k;
            ux[k] = cap.rx[v][idx];
            uy[k] = cap.ry[v][idx];
            if (k == 0) continue;
            tx[k] = tx[k - 1];
            ty[k] = ty[k - 1];
            nk[k] = nk[k - 1];
            int q = cap.nb[v][idx];
            if (k < d && parent[q] == v) {
                tx[k] += sX[q] - sD[q] * cap.x[v];
                ty[k] += sY[q] - sD[q] * cap.y[v];
                ++nk[k];
            }
        }
        double best = -2;
        if (nk[d] == 0) return best;
        for (int i = 0; i < d; ++i)
            for (int j = i + 1; j < d; ++j) {
                if (nk[j] == nk[i]) continue;
                double dx = tx[j] - tx[i], dy = ty[j] - ty[i];
                double vx = -dy, vy = dx;
                double l = std::hypot(vx, vy);
                if (l == 0) continue;
                vx /= l;
                vy /= l;
                const double g[4][2] = {{ux[i], uy[i]}, {ux[i + 1], uy[i + 1]}, {-ux[j], -uy[j]}, {-ux[j + 1], -uy[j + 1]}};
                for (int a = 0; a < 4; ++a) {
                    double ca = g[a][0] * vy - g[a][1] * vx;
                    if (ca <= best) continue;
                    for (int b = 0; b < 4; ++b) {
                        if (b == a) continue;
                        // a ray and its own opposite span no cone (their cross product is exactly zero)
                        if (a + b == 3 && a * b == 2 && j == i + 1) continue;
                        if (a + b == 3 && a * b == 0 && v >= 3 && i == 0 && j == d - 1) continue;
                        double cb = vx * g[b][1] - vy * g[b][0];
                        if (cb <= best) continue;
                        double cab = g[a][0] * g[b][1] - g[a][1] * g[b][0];
                        double mm = std::min(ca, std::min(cb, cab));
                        if (mm > best) best = mm;
                    }
                }
            }
        return best;
    }

    // Some detector of v is dead: every cut edge of v lies strictly within 90 degrees of its
    // direction, on one side (and v does not leave through it).
    bool detector_dead(int v) const {
        if (!dets || v < 3) return false;
        double cx[2 * MAXN], cy[2 * MAXN];
        int nc = 0;
        cx[nc] = cap.x[parent[v]] - cap.x[v];
        cy[nc++] = cap.y[parent[v]] - cap.y[v];
        for (int i = 0; i < nch[v]; ++i) {
            cx[nc] = cap.x[ch[v][i]] - cap.x[v];
            cy[nc++] = cap.y[ch[v][i]] - cap.y[v];
        }
        for (const Det& d : *dets) {
            if (d.v != v) continue;
            if (d.opener >= 0 && parent[v] == d.opener) continue;
            double gx = cap.x[d.toward] - cap.x[v], gy = cap.y[d.toward] - cap.y[v];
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
        uint64_t all = (cap.n >= 64) ? ~0ull : ((1ull << cap.n) - 1);
        uint64_t un = all & ~assigned;
        if (!un) return true;
        uint64_t frontier = assigned & ~closedmask, seen = 0;
        while (frontier) {
            int w = __builtin_ctzll(frontier);
            frontier &= frontier - 1;
            uint64_t nw = cap.adj[w] & un & ~seen;
            seen |= nw;
            frontier |= nw;
        }
        return seen == un;
    }

    void rec(double mu) {
        if (stopped) return;
        if (++nodes > node_limit) {
            stopped = aborted = true;
            return;
        }
        if (sp == 0) {
            ++count;
            slack += tol - mu;
            if (mu < min_mu) min_mu = mu;
            if (minimize) tol = std::nextafter(mu, -2.0);
            if (collect) collect->push_back(std::vector<int>(parent, parent + cap.n));
            if (count >= count_limit) stopped = true;
            return;
        }
        int item = stk[--sp];
        int v = item >> 1;
        if (item & 1) {
            double D = 0, X = 0, Y = 0;
            if (v >= 3) {
                D = cap.c[v];
                X = D * cap.x[v];
                Y = D * cap.y[v];
            }
            for (int i = 0; i < nch[v]; ++i) {
                int u = ch[v][i];
                D += sD[u];
                X += sX[u];
                Y += sY[u];
            }
            sD[v] = D;
            sX[v] = X;
            sY[v] = Y;
            double m = margin_at(v);
            if (m <= tol && !detector_dead(v)) rec(std::max(mu, m));
            stk[sp++] = item;
            return;
        }
        int cand[MAXN], nc = 0;
        for (int k = 0; k < cap.deg[v]; ++k) {
            int q = cap.nb[v][k];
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
                rec(mu);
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
        for (int v = 0; v < cap.n; ++v) {
            parent[v] = (v < 3) ? -2 : -1;
            nch[v] = 0;
        }
        assigned = 7;
        closedmask = 0;
        sp = 0;
        stk[sp++] = 2 * 2;
        stk[sp++] = 1 * 2;
        stk[sp++] = 0 * 2;
        rec(-1.0);
    }

    // margin of one forest given by parent[] (no pruning)
    double forest_margin(const int* par) {
        int order[MAXN], no = 0;
        for (int v = 0; v < cap.n; ++v) {
            parent[v] = par[v];
            nch[v] = 0;
        }
        for (int v = 3; v < cap.n; ++v) ch[par[v]][nch[par[v]]++] = v;
        for (int r = 0; r < 3; ++r) order[no++] = r;
        for (int i = 0; i < no; ++i)
            for (int k = 0; k < nch[order[i]]; ++k) order[no++] = ch[order[i]][k];
        double mu = -1;
        for (int i = no - 1; i >= 0; --i) {
            int v = order[i];
            double D = 0, X = 0, Y = 0;
            if (v >= 3) {
                D = cap.c[v];
                X = D * cap.x[v];
                Y = D * cap.y[v];
            }
            for (int k = 0; k < nch[v]; ++k) {
                int u = ch[v][k];
                D += sD[u];
                X += sX[u];
                Y += sY[u];
            }
            sD[v] = D;
            sX[v] = X;
            sY[v] = Y;
            mu = std::max(mu, margin_at(v));
        }
        return mu;
    }
};

struct Score {
    double f = 1e300;      // objective (smaller is better)
    long long count = -1;  // forests without a strict overlap (exact search), -1 if not known
    long long nodes = 0;
    bool exact = false;
};

static const double KAPPA = 0.45;

// Uniform random rooted forest (Wilson).
static void wilson(const Cap& cap, std::mt19937_64& rng, int* par) {
    bool in[MAXN];
    int nxt[MAXN];
    for (int v = 0; v < cap.n; ++v) {
        in[v] = v < 3;
        par[v] = -2;
    }
    for (int v = 3; v < cap.n; ++v) {
        int u = v;
        while (!in[u]) {
            nxt[u] = cap.nb[u][rng() % cap.deg[u]];
            u = nxt[u];
        }
        u = v;
        while (!in[u]) {
            in[u] = true;
            par[u] = nxt[u];
            u = nxt[u];
        }
    }
}

static Score evaluate(const Cap& cap, double tol, long long node_limit, long long count_limit, int nsamples) {
    Score s;
    Searcher se(cap, tol, node_limit, count_limit);
    se.run();
    s.nodes = se.nodes;
    if (!se.aborted) {
        s.exact = !se.stopped;
        s.count = se.count;
        s.f = se.count + KAPPA * se.slack / (1 + tol);
        return s;
    }
    if (nsamples <= 0) return s;
    std::mt19937_64 rng(12345);
    Searcher ev(cap, tol, 0, 0);
    int par[MAXN];
    double w = 0;
    for (int i = 0; i < nsamples; ++i) {
        wilson(cap, rng, par);
        double mu = ev.forest_margin(par);
        if (mu <= tol) w += 1 + KAPPA * (tol - mu) / (1 + tol);
    }
    s.f = std::max((double)se.count, w / nsamples * cap.forest_count()) + 1e7;
    return s;
}

// The least margin over all rooted forests (branch and bound); `start` is an upper bound to begin with.
static double least_margin(const Cap& cap, double start, long long node_limit, bool* complete) {
    Searcher se(cap, start, node_limit, (long long)4e18);
    se.minimize = true;
    se.run();
    *complete = !se.aborted;
    return se.count ? se.min_mu : start;
}

static bool read_cap(const std::string& path, Cap& cap) {
    std::ifstream in(path);
    if (!in) return false;
    std::string line;
    cap.n = 0;
    while (std::getline(in, line)) {
        size_t p = line.find('#');
        if (p != std::string::npos) line = line.substr(0, p);
        std::istringstream ss(line);
        double a, b, c;
        if (ss >> a >> b >> c) {
            if (cap.n >= MAXN) return false;
            cap.x[cap.n] = a;
            cap.y[cap.n] = b;
            cap.h[cap.n] = c;
            ++cap.n;
        }
    }
    return cap.n >= 3;
}

static std::vector<Det> read_dets(const std::string& path) {
    std::vector<Det> out;
    std::ifstream in(path);
    std::string line;
    while (std::getline(in, line)) {
        if (line.size() < 2 || line[0] != 'D') continue;
        std::istringstream ss(line.substr(1));
        Det d;
        if (ss >> d.v >> d.toward >> d.opener) out.push_back(d);
    }
    return out;
}

static long long count_alive(const Cap& cap, const std::vector<Det>& dets, double tol, long long node_limit,
                             long long count_limit, bool* complete, long long* nodes = nullptr) {
    Searcher se(cap, tol, node_limit, count_limit);
    se.dets = &dets;
    se.run();
    *complete = !se.stopped;
    if (nodes) *nodes = se.nodes;
    return se.count;
}

static bool dets_adjacent(const Cap& cap, const std::vector<Det>& dets) {
    for (const Det& d : dets)
        if (!(cap.adj[d.v] >> d.toward & 1)) return false;
    return true;
}

static void write_cap(const std::string& path, const Cap& cap, const std::string& header) {
    FILE* f = std::fopen(path.c_str(), "w");
    if (!f) return;
    std::fprintf(f, "%s", header.c_str());
    for (int v = 0; v < cap.n; ++v) std::fprintf(f, "%.17g %.17g %.17g\n", cap.x[v], cap.y[v], cap.h[v]);
    std::fclose(f);
}

static void without(const Cap& cap, int i, Cap& out) {
    out.n = 0;
    for (int v = 0; v < cap.n; ++v)
        if (v != i) {
            out.x[out.n] = cap.x[v];
            out.y[out.n] = cap.y[v];
            out.h[out.n] = cap.h[v];
            ++out.n;
        }
}

static bool inside(double px, double py) { return px > 1e-9 && py > 1e-9 && px + py < 1 - 1e-9; }

struct Rng {
    std::mt19937_64 g;
    explicit Rng(uint64_t s) : g(s) {}
    double uni() { return std::uniform_real_distribution<double>(0, 1)(g); }
    double uni(double a, double b) { return a + (b - a) * uni(); }
    double gauss() { return std::normal_distribution<double>(0, 1)(g); }
    int below(int n) { return (int)(g() % (uint64_t)n); }
};

// Insert a vertex at (px, py) at height t above the roof of the others.
static bool place(Cap& cap, int i, double px, double py, double t) {
    Cap rest;
    without(cap, i, rest);
    if (!rest.build()) return false;
    cap.x[i] = px;
    cap.y[i] = py;
    cap.h[i] = rest.roof(px, py) + t;
    return cap.build();
}

static bool random_cap(Cap& cap, int interior, Rng& rng) {
    cap.n = 3;
    cap.x[0] = 0, cap.y[0] = 0, cap.h[0] = 0;
    cap.x[1] = 1, cap.y[1] = 0, cap.h[1] = 0;
    cap.x[2] = 0, cap.y[2] = 1, cap.h[2] = 0;
    if (!cap.build()) return false;
    for (int k = 0; k < interior; ++k) {
        bool done = false;
        for (int tries = 0; tries < 200 && !done; ++tries) {
            double a = rng.uni(), b = rng.uni();
            if (a + b > 1) {
                a = 1 - a;
                b = 1 - b;
            }
            if (!inside(a, b)) continue;
            Cap trial = cap;
            int i = trial.n++;
            trial.x[i] = a;
            trial.y[i] = b;
            trial.h[i] = cap.roof(a, b) + std::pow(10.0, rng.uni(-4, -0.3));
            if (trial.build()) {
                cap = trial;
                done = true;
            }
        }
        if (!done) return false;
    }
    return true;
}

static bool perturb(const Cap& cur, Cap& out, Rng& rng) {
    out = cur;
    int i = 3 + rng.below(cur.n - 3);
    Cap rest;
    without(cur, i, rest);
    if (!rest.build()) return false;
    double t = cur.h[i] - rest.roof(cur.x[i], cur.y[i]);
    if (!(t > 0)) return false;
    double px = cur.x[i], py = cur.y[i];
    int kind = rng.below(10);
    if (kind <= 3) {  // move in the plane, same prominence
        double s = std::pow(10.0, rng.uni(-6, -0.7));
        px += s * rng.gauss();
        py += s * rng.gauss();
    } else if (kind <= 6) {  // change the prominence
        t *= std::exp(rng.gauss() * (rng.below(2) ? 0.2 : 2.0));
    } else if (kind == 7) {  // both
        double s = std::pow(10.0, rng.uni(-6, -0.7));
        px += s * rng.gauss();
        py += s * rng.gauss();
        t *= std::exp(rng.gauss() * 0.5);
    } else if (kind == 8) {  // toward or away from another vertex
        int j = rng.below(cur.n);
        if (j == i) return false;
        double lam = std::pow(10.0, rng.uni(-1.5, 0.5));
        px = cur.x[j] + lam * (px - cur.x[j]);
        py = cur.y[j] + lam * (py - cur.y[j]);
        if (rng.below(2)) t *= lam * lam;
    } else {  // somewhere else
        double a = rng.uni(), b = rng.uni();
        if (a + b > 1) {
            a = 1 - a;
            b = 1 - b;
        }
        px = a;
        py = b;
        if (rng.below(2)) t = std::pow(10.0, rng.uni(-5, -0.3));
    }
    if (!inside(px, py)) return false;
    out.x[i] = px;
    out.y[i] = py;
    out.h[i] = rest.roof(px, py) + t;
    return out.build();
}

static std::string describe(const Cap& cap, const Score& s, double q, int seed, long long it) {
    char buf[512];
    std::snprintf(buf, sizeof buf,
                  "# interior=%d forests=%.6g nonoverlapping=%lld exact=%d least_margin=%.6g seed=%d iter=%lld\n",
                  cap.n - 3, cap.forest_count(), s.count, (int)s.exact, q, seed, it);
    return buf;
}

int main(int argc, char** argv) {
    if (argc < 2) {
        std::fprintf(stderr, "usage: fo_search eval FILE [--tol T] | search --interior N --seed S ...\n");
        return 2;
    }
    std::string cmd = argv[1];
    double tol = 1e-9;
    long long node_limit = 20000000, iters = 200000;
    int interior = 6, seed = 1, nsamples = 400;
    std::string out_dir = ".", init, file;
    double time_limit = 1e18;
    for (int i = 2; i < argc; ++i) {
        std::string a = argv[i];
        auto next = [&]() { return std::string(argv[++i]); };
        if (a == "--tol") tol = std::stod(next());
        else if (a == "--node-limit") node_limit = std::stoll(next());
        else if (a == "--iters") iters = std::stoll(next());
        else if (a == "--interior") interior = std::stoi(next());
        else if (a == "--seed") seed = std::stoi(next());
        else if (a == "--samples") nsamples = std::stoi(next());
        else if (a == "--out") out_dir = next();
        else if (a == "--init") init = next();
        else if (a == "--seconds") time_limit = std::stod(next());
        else file = a;
    }
    if (cmd == "eval") {
        Cap cap;
        if (!read_cap(file, cap) || !cap.build()) {
            std::printf("{\"valid\": false}\n");
            return 1;
        }
        Score s = evaluate(cap, tol, node_limit, (long long)4e18, 0);
        bool complete = false;
        double q = least_margin(cap, 1.0, node_limit, &complete);
        std::printf("{\"valid\": true, \"interior\": %d, \"forests\": %.17g, \"nonoverlapping\": %lld, \"exact\": %s, "
                    "\"nodes\": %lld, \"least_margin\": %.6g, \"least_margin_complete\": %s, \"tol\": %g}\n",
                    cap.n - 3, cap.forest_count(), s.count, s.exact ? "true" : "false", s.nodes, q,
                    complete ? "true" : "false", tol);
        return 0;
    }
    if (cmd == "frame") {
        // the frame game: forests of the frame without a first-order overlap and without a dead detector
        Cap cap;
        if (!read_cap(file, cap) || !cap.build()) {
            std::printf("{\"valid\": false}\n");
            return 1;
        }
        std::vector<Det> dets = read_dets(file);
        bool c1 = false, c2 = false;
        long long nodes = 0;
        std::vector<Det> none;
        long long plain = count_alive(cap, none, tol, node_limit, (long long)4e18, &c1);
        long long alive = count_alive(cap, dets, tol, node_limit, (long long)4e18, &c2, &nodes);
        std::printf("{\"valid\": true, \"interior\": %d, \"forests\": %.17g, \"nonoverlapping\": %lld, \"detectors\": %d, "
                    "\"adjacent\": %s, \"alive\": %lld, \"complete\": %s, \"nodes\": %lld}\n",
                    cap.n - 3, cap.forest_count(), plain, (int)dets.size(), dets_adjacent(cap, dets) ? "true" : "false",
                    alive, (c1 && c2) ? "true" : "false", nodes);
        return 0;
    }
    if (cmd == "frame-search") {
        // move the frame (and sealing) vertices to lower the number of alive forests
        Cap cur;
        if (!read_cap(file, cur) || !cur.build()) {
            std::fprintf(stderr, "bad input\n");
            return 1;
        }
        std::vector<Det> dets = read_dets(file);
        if (!dets_adjacent(cur, dets)) {
            std::fprintf(stderr, "a detector is not on an edge\n");
            return 1;
        }
        Rng rng((uint64_t)seed * 104729ull + 3);
        bool complete = false;
        long long best = count_alive(cur, dets, tol, node_limit, (long long)4e18, &complete);
        auto t0 = std::chrono::steady_clock::now();
        auto elapsed = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
        std::printf("start interior=%d detectors=%d alive=%lld complete=%d\n", cur.n - 3, (int)dets.size(), best, (int)complete);
        std::fflush(stdout);
        char name[256];
        auto save = [&](const char* tag) {
            std::snprintf(name, sizeof name, "%s/%s_s%d.txt", out_dir.c_str(), tag, seed);
            FILE* f = std::fopen(name, "w");
            if (!f) return;
            std::fprintf(f, "# alive=%lld\n", best);
            for (int v = 0; v < cur.n; ++v) std::fprintf(f, "%.17g %.17g %.17g\n", cur.x[v], cur.y[v], cur.h[v]);
            for (const Det& d : dets) std::fprintf(f, "D %d %d %d\n", d.v, d.toward, d.opener);
            std::fclose(f);
        };
        for (long long it = 1; it <= iters && elapsed() < time_limit && best > 0; ++it) {
            Cap cand;
            if (!perturb(cur, cand, rng)) continue;
            if (!dets_adjacent(cand, dets)) continue;
            long long a = count_alive(cand, dets, tol, node_limit, best + 1, &complete);
            if (!complete) continue;  // more alive forests than now, or too large to search
            if (a <= best) {
                bool better = a < best;
                cur = cand;
                best = a;
                if (better) {
                    std::printf("it=%lld alive=%lld t=%.0fs\n", it, best, elapsed());
                    std::fflush(stdout);
                    save("frame_best");
                }
            }
        }
        save("frame_last");
        std::printf("end alive=%lld t=%.0fs\n", best, elapsed());
        return 0;
    }
    if (cmd == "augment") {
        // try `iters` random insertions of one more vertex and keep the one with the fewest
        // nonoverlapping forests; repeat `interior` times
        Cap cur;
        if (!read_cap(file, cur) || !cur.build()) {
            std::fprintf(stderr, "bad input\n");
            return 1;
        }
        Rng rng((uint64_t)seed * 7919ull + 5);
        Score sc = evaluate(cur, tol, node_limit, (long long)4e18, 0);
        std::printf("start interior=%d forests=%.6g count=%lld exact=%d\n", cur.n - 3, cur.forest_count(), sc.count, (int)sc.exact);
        char name[256];
        for (int round = 0; round < interior; ++round) {
            Cap best;
            Score bs;
            bs.count = (long long)4e18;
            double hmax = 0;
            for (int v = 3; v < cur.n; ++v) hmax = std::max(hmax, cur.h[v]);
            for (long long it = 0; it < iters; ++it) {
                int f = rng.below(cur.nf);
                double w[3];
                double sum = 0;
                for (int k = 0; k < 3; ++k) {
                    w[k] = std::pow(rng.uni(), rng.below(2) ? 1.0 : 6.0) + 1e-6;
                    sum += w[k];
                }
                double px = 0, py = 0;
                for (int k = 0; k < 3; ++k) {
                    px += w[k] / sum * cur.x[cur.faces[f][k]];
                    py += w[k] / sum * cur.y[cur.faces[f][k]];
                }
                if (!inside(px, py)) continue;
                Cap cand = cur;
                int i = cand.n++;
                cand.x[i] = px;
                cand.y[i] = py;
                cand.h[i] = cur.roof(px, py) + hmax * std::pow(10.0, rng.uni(-9, -1));
                if (!cand.build()) continue;
                Score s2 = evaluate(cand, tol, node_limit, bs.count, 0);
                if (!s2.exact) continue;
                if (s2.count < bs.count) {
                    bs = s2;
                    best = cand;
                }
            }
            if (bs.count >= (long long)4e18) break;
            cur = best;
            sc = bs;
            std::printf("round %d interior=%d forests=%.6g count=%lld\n", round + 1, cur.n - 3, cur.forest_count(), sc.count);
            std::fflush(stdout);
            std::snprintf(name, sizeof name, "%s/aug_n%d_s%d.txt", out_dir.c_str(), cur.n - 3, seed);
            write_cap(name, cur, describe(cur, sc, -1, seed, round));
            if (sc.count == 0) break;
        }
        return 0;
    }
    if (cmd != "search") return 2;
    Rng rng((uint64_t)seed * 1000003ull + 17);
    Cap cur;
    if (!init.empty()) {
        if (!read_cap(init, cur) || !cur.build()) {
            std::fprintf(stderr, "bad init\n");
            return 1;
        }
    } else {
        // the best of a few random caps
        double bestf = 1e300;
        Cap trial;
        for (int k = 0; k < 20; ++k) {
            if (!random_cap(trial, interior, rng)) continue;
            Score s = evaluate(trial, tol, node_limit / 10, (long long)4e18, nsamples);
            if (s.f < bestf) {
                bestf = s.f;
                cur = trial;
            }
        }
        if (bestf >= 1e300) {
            std::fprintf(stderr, "no start\n");
            return 1;
        }
    }
    Score sc = evaluate(cur, tol, node_limit, (long long)4e18, nsamples);
    double q = -1;  // least margin once nonoverlapping == 0
    auto t0 = std::chrono::steady_clock::now();
    auto elapsed = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
    std::printf("start interior=%d f=%.4f count=%lld exact=%d\n", cur.n - 3, sc.f, sc.count, (int)sc.exact);
    std::fflush(stdout);
    long long last_improve = 0;
    char name[256];
    for (long long it = 1; it <= iters && elapsed() < time_limit; ++it) {
        Cap cand;
        if (!perturb(cur, cand, rng)) continue;
        if (sc.exact && sc.count == 0) {
            // phase B: enlarge the least margin
            Searcher se(cand, q, node_limit, 1);
            se.run();
            if (se.aborted || se.count > 0) continue;
            bool complete = false;
            double q2 = least_margin(cand, 1.0, node_limit, &complete);
            if (!complete || q2 < q) continue;
            if (q2 > q * 1.02) {
                std::printf("it=%lld margin %.6g -> %.6g  t=%.0fs\n", it, q, q2, elapsed());
                std::fflush(stdout);
                last_improve = it;
                Score z;
                z.count = 0;
                z.exact = true;
                std::snprintf(name, sizeof name, "%s/zero_n%d_s%d.txt", out_dir.c_str(), cand.n - 3, seed);
                write_cap(name, cand, describe(cand, z, q2, seed, it));
            }
            cur = cand;
            q = q2;
            continue;
        }
        long long cl = sc.exact ? sc.count + 1 : (long long)4e18;
        Score s2 = evaluate(cand, tol, node_limit, cl, nsamples);
        if (sc.exact && !s2.exact) continue;  // more forests than now, or too large to search
        if (s2.f <= sc.f) {
            bool better = s2.count < sc.count || (!sc.exact && s2.f < sc.f * 0.98);
            cur = cand;
            sc = s2;
            if (better) {
                last_improve = it;
                std::printf("it=%lld f=%.4f count=%lld exact=%d nodes=%lld t=%.0fs\n", it, sc.f, sc.count,
                            (int)sc.exact, sc.nodes, elapsed());
                std::fflush(stdout);
                if (sc.exact && sc.count <= 20) {
                    std::snprintf(name, sizeof name, "%s/best_n%d_s%d.txt", out_dir.c_str(), cur.n - 3, seed);
                    write_cap(name, cur, describe(cur, sc, -1, seed, it));
                }
                if (sc.exact && sc.count == 0) {
                    bool complete = false;
                    q = least_margin(cur, 1.0, node_limit, &complete);
                    std::printf("ZERO interior=%d seed=%d it=%lld least_margin=%.6g\n", cur.n - 3, seed, it, q);
                    std::fflush(stdout);
                    std::snprintf(name, sizeof name, "%s/zero_n%d_s%d.txt", out_dir.c_str(), cur.n - 3, seed);
                    write_cap(name, cur, describe(cur, sc, q, seed, it));
                }
            }
        }
    }
    std::printf("end interior=%d seed=%d f=%.4f count=%lld exact=%d margin=%.6g last_improve=%lld t=%.0fs\n",
                cur.n - 3, seed, sc.f, sc.count, (int)sc.exact, q, last_improve, elapsed());
    std::snprintf(name, sizeof name, "%s/last_n%d_s%d.txt", out_dir.c_str(), cur.n - 3, seed);
    write_cap(name, cur, describe(cur, sc, q, seed, iters));
    return 0;
}
