// fo_table: count the rooted forests without a strict first-order overlap, from exact tables.
//
// The input is written by `python -m durer.fo table` from exact rational data, so that caps with
// deeply nested scales (the template) can be handled in double precision:
//   n
//   for every vertex v:  deg  nb_0 .. nb_{deg-1}          neighbours counterclockwise
//   for every vertex v:  the ids of the faces between consecutive rays, then the edge ids of the rays
//   for every vertex v:  deg pairs  ux uy                  unit rays to the neighbours
//   for every pair (v, u):  wx wy                          c_u (P_u - P_v), scaled
// The displacement of a branch hanging at v is the sum of w[v][u] over the vertices u of the
// branch (no cancellation of large terms, unlike a moment minus a multiple of P_v).
//
//   fo_table FILE [--tol T] [--node-limit N] [--limit K] [--dump OUT] [--memo]
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>

typedef unsigned __int128 Mask;
static const int MAXN = 96;
static const int MAXD = 40;

static inline int ctz128(Mask m) {
    uint64_t lo = (uint64_t)m;
    if (lo) return __builtin_ctzll(lo);
    return 64 + __builtin_ctzll((uint64_t)(m >> 64));
}
static inline Mask bit(int v) { return (Mask)1 << v; }

struct Table {
    int n = 0;
    int deg[MAXN];
    int nb[MAXN][MAXD];
    double rx[MAXN][MAXD], ry[MAXN][MAXD];
    std::vector<double> wx, wy;  // [v * n + u]
    Mask adj[MAXN];
    bool read(const std::string& path) {
        std::ifstream in(path);
        if (!in) return false;
        in >> n;
        if (n < 3 || n > MAXN) return false;
        for (int v = 0; v < n; ++v) {
            in >> deg[v];
            if (deg[v] > MAXD) return false;
            adj[v] = 0;
            for (int k = 0; k < deg[v]; ++k) {
                in >> nb[v][k];
                adj[v] |= bit(nb[v][k]);
            }
        }
        for (int pass = 0; pass < 2; ++pass)  // face ids and edge ids (not used here)
            for (int v = 0; v < n; ++v) {
                int d, x;
                in >> d;
                for (int k = 0; k < d; ++k) in >> x;
            }
        for (int v = 0; v < n; ++v)
            for (int k = 0; k < deg[v]; ++k) {
                in >> rx[v][k] >> ry[v][k];
                double l = std::hypot(rx[v][k], ry[v][k]);
                rx[v][k] /= l;
                ry[v][k] /= l;
            }
        wx.assign((size_t)n * n, 0);
        wy.assign((size_t)n * n, 0);
        for (int v = 0; v < n; ++v)
            for (int u = 0; u < n; ++u) in >> wx[(size_t)v * n + u] >> wy[(size_t)v * n + u];
        return (bool)in;
    }
};

struct Searcher {
    const Table& t;
    double tol;
    long long node_limit, count_limit;
    long long count = 0, nodes = 0, pruned = 0;
    bool stopped = false, aborted = false;
    int parent[MAXN];
    Mask closedmask = 0, assigned = 0, all = 0;
    int nch[MAXN];
    int ch[MAXN][MAXD];
    Mask sub[MAXN];
    int stk[4 * MAXN];
    int sp = 0;
    FILE* dump = nullptr;
    long long prune_at[MAXN];

    Searcher(const Table& tb, double tl, long long nl, long long cl) : t(tb), tol(tl), node_limit(nl), count_limit(cl) {
        for (int v = 0; v < t.n; ++v) {
            all |= bit(v);
            prune_at[v] = 0;
        }
    }

    double margin_at(int v) const {
        const int m = t.deg[v];
        const int d = (v < 3) ? m - 1 : m;
        int k0 = 0;
        if (v >= 3)
            while (t.nb[v][k0] != parent[v]) ++k0;
        double ux[MAXD + 1], uy[MAXD + 1], tx[MAXD + 1], ty[MAXD + 1];
        int nk[MAXD + 1];
        tx[0] = ty[0] = 0;
        nk[0] = 0;
        const double* wxv = &t.wx[(size_t)v * t.n];
        const double* wyv = &t.wy[(size_t)v * t.n];
        for (int k = 0; k <= d; ++k) {
            int idx = (v >= 3) ? (k0 + k) % m : k;
            ux[k] = t.rx[v][idx];
            uy[k] = t.ry[v][idx];
            if (k == 0) continue;
            tx[k] = tx[k - 1];
            ty[k] = ty[k - 1];
            nk[k] = nk[k - 1];
            int q = t.nb[v][idx];
            if (k < d && parent[q] == v) {
                double sx = 0, sy = 0;
                for (Mask s = sub[q]; s; s &= s - 1) {
                    int u = ctz128(s);
                    sx += wxv[u];
                    sy += wyv[u];
                }
                tx[k] += sx;
                ty[k] += sy;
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

    bool reachable() const {
        Mask un = all & ~assigned;
        if (!un) return true;
        Mask frontier = assigned & ~closedmask, seen = 0;
        while (frontier) {
            int w = ctz128(frontier);
            frontier &= frontier - 1;
            Mask nw = t.adj[w] & un & ~seen;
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
            if (dump) {
                for (int v = 0; v < t.n; ++v) std::fprintf(dump, "%d%c", parent[v], v + 1 < t.n ? ' ' : '\n');
            }
            if (count >= count_limit) stopped = true;
            return;
        }
        int item = stk[--sp];
        int v = item >> 1;
        if (item & 1) {
            Mask s = (v >= 3) ? bit(v) : 0;
            for (int i = 0; i < nch[v]; ++i) s |= sub[ch[v][i]];
            sub[v] = s;
            double m = (v >= 3) ? margin_at(v) : -2;
            if (m <= tol) rec();
            else {
                ++pruned;
                ++prune_at[v];
            }
            stk[sp++] = item;
            return;
        }
        int cand[MAXD], nc = 0;
        for (int k = 0; k < t.deg[v]; ++k) {
            int q = t.nb[v][k];
            if (parent[q] == -1) cand[nc++] = q;
        }
        closedmask |= bit(v);
        for (uint32_t mask = 0; mask < (1u << nc); ++mask) {
            nch[v] = 0;
            for (int i = 0; i < nc; ++i)
                if (mask >> i & 1) {
                    parent[cand[i]] = v;
                    ch[v][nch[v]++] = cand[i];
                    assigned |= bit(cand[i]);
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
                assigned &= ~bit(ch[v][i]);
            }
            if (stopped) break;
        }
        nch[v] = 0;
        closedmask &= ~bit(v);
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

int main(int argc, char** argv) {
    if (argc < 2) {
        std::fprintf(stderr, "usage: fo_table FILE [--tol T] [--node-limit N] [--limit K] [--dump OUT]\n");
        return 2;
    }
    std::string file, dump;
    double tol = 1e-9;
    long long node_limit = (long long)4e18, limit = (long long)4e18;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--tol") tol = std::stod(argv[++i]);
        else if (a == "--node-limit") node_limit = std::stoll(argv[++i]);
        else if (a == "--limit") limit = std::stoll(argv[++i]);
        else if (a == "--dump") dump = argv[++i];
        else file = a;
    }
    Table t;
    if (!t.read(file)) {
        std::fprintf(stderr, "cannot read %s\n", file.c_str());
        return 1;
    }
    Searcher se(t, tol, node_limit, limit);
    if (!dump.empty()) se.dump = std::fopen(dump.c_str(), "w");
    auto t0 = std::chrono::steady_clock::now();
    se.run();
    double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    if (se.dump) std::fclose(se.dump);
    std::printf("{\"vertices\": %d, \"nonoverlapping\": %lld, \"complete\": %s, \"nodes\": %lld, \"pruned\": %lld, "
                "\"seconds\": %.2f, \"tol\": %g}\n",
                t.n, se.count, se.stopped ? "false" : "true", se.nodes, se.pruned, sec, tol);
    return 0;
}
