// ============================================================================
// fo_zdd: is there a rooted forest without an overlap in the first-order model?
//
// The first-order model (limit of a strong squeeze, python/durer/fo.py) decides the overlap of
// two faces A, B at a vertex v from the set W of vertices hanging from v between them. This
// program keeps the ZDD of all rooted forests and removes families of overlapping forests:
//
//   1. draw forests uniformly from what is left;
//   2. a forest with an overlap at (v, A, B) gives a clause "the parent edge of v is not in X,
//      and each tracked vertex hangs from v through X exactly as in this forest", where the
//      tracked vertices are the largest contributors c_u |P_u - P_v| and are enough to decide
//      the overlap whatever the others do (the same form as the leaves of docs/proof.md);
//   3. the clause is removed from the ZDD by BranchFilter (exact), and the loop repeats.
//
// It stops when nothing is left (every forest overlaps in the first-order model; the tests are
// signs computed with MPFR from tables of 160 digits) or when a drawn forest has no overlap.
// The clauses are written in the format of output/proof/leaves.jsonl, so that durer.certify can
// check them with interval arithmetic afterwards.
//
// A second kind of clause is the path of glued faces from A to B in the drawn forest: every forest
// in which the edges crossed by this path are glued places A and B in the same way (the format of
// output/proof/seeds.jsonl). It is used when the path is short or when no first kind is found.
//
//   fo_zdd --grh G --table T --out-dir D [--tol 0] [--prec 512] [--batch 4] [--per-sample 2]
//          [--max-tracked 16] [--path-max 8] [--seed S] [--max-rounds R] [--all-valid N] [--quiet]
// ============================================================================
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include <tdzdd/DdSpec.hpp>
#include <tdzdd/DdStructure.hpp>
#include <tdzdd/util/Graph.hpp>

#include "BigUInt.hpp"
#include "SpanningTree.hpp"
#include "UnfoldingFilter.hpp"
#include "branch_filter.hpp"
#include "mp.hpp"

namespace {

using Mask = BigUInt<4>;

struct Table {
    int n = 0;
    std::vector<std::vector<int>> nb, face, edge;
    std::vector<std::vector<R>> rx, ry, rn;  // rays to the neighbours (not normalised) and their lengths
    std::vector<R> wx, wy;                   // [v * n + u] = c_u (P_u - P_v)
    static bool num(std::istream& in, R& r) {
        std::string tok;
        if (!(in >> tok)) return false;
        return mpfr_set_str(r.v, tok.c_str(), 10, MPFR_RNDN) == 0;
    }
    bool read(const std::string& path) {
        std::ifstream in(path);
        if (!in) return false;
        in >> n;
        nb.resize(n), face.resize(n), edge.resize(n), rx.resize(n), ry.resize(n), rn.resize(n);
        for (int v = 0; v < n; ++v) {
            int d;
            in >> d;
            nb[v].resize(d);
            for (int& x : nb[v]) in >> x;
        }
        for (int v = 0; v < n; ++v) {
            int d;
            in >> d;
            face[v].resize(d);
            for (int& x : face[v]) in >> x;
        }
        for (int v = 0; v < n; ++v) {
            int d;
            in >> d;
            edge[v].resize(d);
            for (int& x : edge[v]) in >> x;
        }
        for (int v = 0; v < n; ++v) {
            rx[v].resize(nb[v].size());
            ry[v].resize(nb[v].size());
            rn[v].resize(nb[v].size());
            for (size_t k = 0; k < nb[v].size(); ++k) {
                if (!num(in, rx[v][k]) || !num(in, ry[v][k])) return false;
                rn[v][k] = sqrt(rx[v][k] * rx[v][k] + ry[v][k] * ry[v][k]);
            }
        }
        wx.resize((size_t)n * n);
        wy.resize((size_t)n * n);
        for (int v = 0; v < n; ++v)
            for (int u = 0; u < n; ++u)
                if (!num(in, wx[(size_t)v * n + u]) || !num(in, wy[(size_t)v * n + u])) return false;
        return true;
    }
};

// Sets that do not contain the given edges.
class ExcludeEdges : public tdzdd::StatelessDdSpec<ExcludeEdges, 2> {
    int n;
    std::vector<char> ex;

public:
    ExcludeEdges(int num_edges, const std::set<int>& s) : n(num_edges), ex(num_edges, 0) {
        for (int e : s) ex[e] = 1;
    }
    int getRoot() const { return n; }
    int getChild(int level, int value) const {
        if (value == 1 && ex[n - level]) return 0;
        return level == 1 ? -1 : level - 1;
    }
};

struct Counts {
    std::vector<std::vector<double>> c;
    double of(tdzdd::NodeId f) const {
        if (f.row() == 0) return f.col() == 1 ? 1.0 : 0.0;
        return c[f.row()][f.col()];
    }
};

Counts count_nodes(const tdzdd::DdStructure<2>& dd) {
    const auto& tab = *dd.getDiagram();
    Counts k;
    k.c.resize(tab.numRows());
    for (int i = 1; i < tab.numRows(); ++i) {
        const auto& row = tab[i];
        k.c[i].resize(row.size());
        for (size_t j = 0; j < row.size(); ++j) k.c[i][j] = k.of(row[j].branch[0]) + k.of(row[j].branch[1]);
    }
    return k;
}

std::vector<char> draw(const tdzdd::DdStructure<2>& dd, const Counts& k, int num_edges, std::mt19937_64& rng) {
    std::vector<char> cut(num_edges, 0);
    tdzdd::NodeId f = dd.root();
    std::uniform_real_distribution<double> U(0.0, 1.0);
    while (f.row() != 0) {
        const tdzdd::NodeId f0 = dd.child(f, 0), f1 = dd.child(f, 1);
        const double c0 = k.of(f0), c1 = k.of(f1);
        const bool one = U(rng) * (c0 + c1) < c1;
        if (one) cut[num_edges - f.row()] = 1;
        f = one ? f1 : f0;
    }
    if (f.col() != 1) throw std::runtime_error("sampling reached the 0-terminal");
    return cut;
}

struct Clause {
    int v, A, B;
    std::vector<int> X, tracked, pattern;
    double margin;
    std::string key() const {
        std::ostringstream os;
        os << v << "|";
        for (int x : X) os << x << ",";
        os << "|";
        for (int x : tracked) os << x << ",";
        os << "|";
        for (int x : pattern) os << x;
        return os.str();
    }
    std::string json() const {
        std::ostringstream os;
        auto list = [&](const std::vector<int>& a) {
            os << "[";
            for (size_t i = 0; i < a.size(); ++i) os << (i ? ", " : "") << a[i];
            os << "]";
        };
        os << "{\"v\": " << v << ", \"A\": " << A << ", \"B\": " << B << ", \"X\": ";
        list(X);
        os << ", \"tracked\": ";
        list(tracked);
        os << ", \"pattern\": ";
        list(pattern);
        os << "}";
        return os.str();
    }
};

struct Model {
    const Table& t;
    int n;
    R tol;
    int max_tracked;
    std::vector<std::vector<int>> order;  // per v: the other interior vertices, largest |w| first
    std::vector<std::vector<R>> suffix;   // suffix[v][k] = sum of |w[v][order[k..]]|

    Model(const Table& tb, double tl, int mt) : t(tb), n(tb.n), max_tracked(mt) {
        mpfr_set_d(tol.v, tl, MPFR_RNDN);
        order.resize(n);
        suffix.resize(n);
        for (int v = 3; v < n; ++v) {
            std::vector<std::pair<R, int>> a;
            for (int u = 3; u < n; ++u)
                if (u != v) {
                    const R& x = t.wx[(size_t)v * n + u];
                    const R& y = t.wy[(size_t)v * n + u];
                    a.push_back({sqrt(x * x + y * y), u});
                }
            std::sort(a.begin(), a.end(), [](const auto& p, const auto& q) { return p.first > q.first || (p.first == q.first && p.second < q.second); });
            suffix[v].resize(a.size() + 1);
            for (int k = (int)a.size() - 1; k >= 0; --k) suffix[v][k] = suffix[v][k + 1] + a[k].first;
            for (auto& p : a) order[v].push_back(p.second);
        }
    }

    // parent[] from the cut edges; false if they are not a rooted forest
    // lead2[v]: for a vertex on the path that joins two rim corners through the interior (split
    // forests), the neighbour along the path that is not its parent; -1 otherwise.
    bool forest(const std::vector<char>& cut, const std::vector<std::pair<int, int>>& edges, std::vector<int>& parent,
                std::vector<int>* lead2 = nullptr) const {
        std::vector<std::vector<int>> adjv(n);
        for (size_t e = 0; e < edges.size(); ++e) {
            if (!cut[e]) continue;
            int a = edges[e].first, b = edges[e].second;
            if (a < 3 && b < 3) continue;
            adjv[a].push_back(b);
            adjv[b].push_back(a);
        }
        parent.assign(n, -1);
        std::vector<int> todo{0, 1, 2};
        for (int r = 0; r < 3; ++r) parent[r] = -2;
        for (size_t i = 0; i < todo.size(); ++i) {
            int v = todo[i];
            for (int u : adjv[v])
                if (parent[u] == -1) {
                    parent[u] = v;
                    todo.push_back(u);
                }
        }
        if ((int)todo.size() != n) return false;
        if (lead2) {
            lead2->assign(n, -1);
            for (int a = 0; a < n; ++a)
                for (int b : adjv[a])
                    if (a < b && parent[a] != b && parent[b] != a) {
                        (*lead2)[a] = b;
                        (*lead2)[b] = a;
                        for (int w = a; parent[w] >= 0; w = parent[w]) (*lead2)[parent[w]] = w;
                        for (int w = b; parent[w] >= 0; w = parent[w]) (*lead2)[parent[w]] = w;
                    }
        }
        return true;
    }

    // All clauses of one forest (at most one per vertex: the one with the fewest tracked vertices).
    // Returns true if the forest has an overlap; `pairs` lists the overlapping (v, A, B).
    bool analyse(const std::vector<int>& parent, std::vector<Clause>& clauses,
                 std::vector<std::array<int, 3>>* pairs = nullptr, const std::vector<int>* lead2 = nullptr) const {
        std::vector<std::vector<int>> ch(n);
        for (int v = 3; v < n; ++v) ch[parent[v]].push_back(v);
        std::vector<int> ordv{0, 1, 2};
        for (size_t i = 0; i < ordv.size(); ++i)
            for (int u : ch[ordv[i]]) ordv.push_back(u);
        std::vector<std::vector<char>> sub(n, std::vector<char>(n, 0));
        for (int i = n - 1; i >= 0; --i) {
            int v = ordv[i];
            if (v >= 3) sub[v][v] = 1;
            for (int u : ch[v])
                for (int w = 0; w < n; ++w)
                    if (sub[u][w]) sub[v][w] = 1;
        }
        bool any = false;
        const R zero;
        // Interior vertices only. The fan of a rim corner is at most 90 degrees wide here and every
        // vertex lies inside the rim triangle, so no pair of faces at a rim corner can be pushed
        // into its cone; python/durer/fo.py tests the rim corners too and they never fire.
        for (int v = 3; v < n; ++v) {
            if (ch[v].empty()) continue;
            const int m = (int)t.nb[v].size(), d = m;
            int k0 = 0;
            while (t.nb[v][k0] != parent[v]) ++k0;
            std::vector<R> tx(d + 1), ty(d + 1);
            std::vector<int> nk(d + 1, 0), ridx(d + 1), nbar(d + 1, 0);
            const int barrier = lead2 ? (*lead2)[v] : -1;
            const R* wxv = &t.wx[(size_t)v * n];
            const R* wyv = &t.wy[(size_t)v * n];
            for (int k = 0; k <= d; ++k) {
                int idx = (k0 + k) % m;
                ridx[k] = idx;
                if (k == 0) continue;
                tx[k] = tx[k - 1], ty[k] = ty[k - 1], nk[k] = nk[k - 1], nbar[k] = nbar[k - 1];
                int q = t.nb[v][idx];
                if (k < d && q == barrier) {
                    ++nbar[k];
                } else if (k < d && parent[q] == v) {
                    for (int u = 3; u < n; ++u)
                        if (sub[q][u]) tx[k] = tx[k] + wxv[u], ty[k] = ty[k] + wyv[u];
                    ++nk[k];
                }
            }
            bool have = false;
            Clause best;
            for (int i = 0; i < d; ++i)
                for (int j = i + 1; j < d; ++j) {
                    if (nk[j] == nk[i] || nbar[j] != nbar[i]) continue;
                    // generators: rays i, i+1 and minus rays j, j+1 (signs kept apart)
                    const int gi[4] = {ridx[i], ridx[i + 1], ridx[j], ridx[j + 1]};
                    const int gs[4] = {1, 1, -1, -1};
                    // J(D) strictly inside the cone, with room for a perturbation of length loss
                    auto cone = [&](const R& Dx, const R& Dy, const R& loss) {
                        if (Dx.is_zero() && Dy.is_zero()) return false;
                        const R nD = sqrt(Dx * Dx + Dy * Dy);
                        bool okA[4], okB[4];
                        for (int a = 0; a < 4; ++a) {
                            const R& gx = t.rx[v][gi[a]];
                            const R& gy = t.ry[v][gi[a]];
                            // cross(g, J D) = g . D ;  cross(J D, g) = -(g . D)
                            R dotp = gx * Dx + gy * Dy;
                            if (gs[a] < 0) dotp = -dotp;
                            const R need = (loss + tol * nD) * t.rn[v][gi[a]];
                            okA[a] = dotp > need;
                            okB[a] = (-dotp) > need;
                        }
                        for (int a = 0; a < 4; ++a) {
                            if (!okA[a]) continue;
                            for (int b = 0; b < 4; ++b) {
                                if (b == a || !okB[b]) continue;
                                if (a + b == 3 && a * b == 2 && j == i + 1) continue;
                                if (a + b == 3 && a * b == 0 && i == 0 && j == d - 1) continue;
                                R cab = t.rx[v][gi[a]] * t.ry[v][gi[b]] - t.ry[v][gi[a]] * t.rx[v][gi[b]];
                                if (gs[a] * gs[b] < 0) cab = -cab;
                                if (cab > tol * t.rn[v][gi[a]] * t.rn[v][gi[b]]) return true;
                            }
                        }
                        return false;
                    };
                    if (!cone(tx[j] - tx[i], ty[j] - ty[i], zero)) continue;
                    any = true;
                    if (pairs) pairs->push_back({v, t.face[v][ridx[i]], t.face[v][ridx[j]]});
                    // W: the vertices hanging through the rays i+1 .. j
                    std::vector<char> inW(n, 0);
                    for (int k = i + 1; k <= j; ++k) {
                        int q = t.nb[v][ridx[k]];
                        if (k < d && parent[q] == v && q != barrier)
                            for (int u = 3; u < n; ++u)
                                if (sub[q][u]) inW[u] = 1;
                    }
                    R Dx, Dy;
                    const int lim = std::min(max_tracked, (int)order[v].size());
                    for (int k = 1; k <= lim; ++k) {
                        int u = order[v][k - 1];
                        if (inW[u]) Dx = Dx + wxv[u], Dy = Dy + wyv[u];
                        if (have && k >= (int)best.tracked.size()) break;
                        if (cone(Dx, Dy, suffix[v][k])) {
                            Clause c;
                            c.v = v;
                            c.A = t.face[v][ridx[i]];
                            c.B = t.face[v][ridx[j]];
                            for (int r = i + 1; r <= j; ++r) c.X.push_back(t.edge[v][ridx[r]]);
                            std::sort(c.X.begin(), c.X.end());
                            for (int r = 0; r < k; ++r) {
                                c.tracked.push_back(order[v][r]);
                                c.pattern.push_back(inW[order[v][r]] ? 1 : 0);
                            }
                            c.margin = 0;
                            best = c;
                            have = true;
                            break;
                        }
                    }
                }
            if (have) clauses.push_back(best);
        }
        std::sort(clauses.begin(), clauses.end(), [](const Clause& a, const Clause& b) {
            return a.tracked.size() < b.tracked.size() || (a.tracked.size() == b.tracked.size() && a.X.size() > b.X.size());
        });
        return any;
    }
};

}  // namespace

int main(int argc, char** argv) {
    std::string grh_path, table_path, out_dir;
    double tol = 0;
    long prec = 512;
    int batch = 4, per_sample = 2, max_tracked = 16, path_max = 8;
    long max_rounds = 100000000, all_valid = 0;
    unsigned long long seed = 20261129ULL;
    bool quiet = false;
    int split_p = -1, split_q = -1;  // --split p,q: rim corners p and q joined through the interior
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto val = [&]() -> std::string {
            if (i + 1 >= argc) { std::cerr << "missing value for " << a << "\n"; std::exit(2); }
            return argv[++i];
        };
        if (a == "--grh") grh_path = val();
        else if (a == "--table") table_path = val();
        else if (a == "--out-dir") out_dir = val();
        else if (a == "--tol") tol = std::stod(val());
        else if (a == "--prec") prec = std::stol(val());
        else if (a == "--batch") batch = std::stoi(val());
        else if (a == "--per-sample") per_sample = std::stoi(val());
        else if (a == "--max-tracked") max_tracked = std::stoi(val());
        else if (a == "--path-max") path_max = std::stoi(val());
        else if (a == "--max-rounds") max_rounds = std::stol(val());
        else if (a == "--all-valid") all_valid = std::stol(val());
        else if (a == "--seed") seed = std::stoull(val());
        else if (a == "--quiet") quiet = true;
        else if (a == "--split") { std::string v = val(); split_p = v[0] - '0'; split_q = v[2] - '0'; }
        else { std::cerr << "unknown argument " << a << "\n"; return 2; }
    }
    if (grh_path.empty() || table_path.empty() || out_dir.empty()) {
        std::cerr << "usage: fo_zdd --grh G --table T --out-dir D\n";
        return 2;
    }
    auto t0 = std::chrono::steady_clock::now();
    auto secs = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };

    mpfr_set_default_prec(prec);
    Table t;
    if (!t.read(table_path)) { std::cerr << "cannot read " << table_path << "\n"; return 1; }
    std::vector<std::pair<int, int>> edges;
    {
        std::ifstream in(grh_path);
        int a, b;
        while (in >> a >> b) edges.push_back({a, b});
    }
    const int num_edges = (int)edges.size();
    if (num_edges > 256) { std::cerr << "more than 256 edges\n"; return 2; }

    tdzdd::MessageHandler::showMessages(false);
    tdzdd::Graph G;
    G.readEdges(grh_path);
    if (G.edgeSize() != num_edges) { std::cerr << "edge count mismatch\n"; return 1; }
    SpanningTree ST(G);
    tdzdd::DdStructure<2> dd(ST, false);
    dd.zddReduce();
    const bool split = split_p >= 0;
    if (!split) {
        // rooted forests: the rim edges 0-1 and 0-2 are cut
        for (int e = 0; e < num_edges; ++e) {
            int a = std::min(edges[e].first, edges[e].second), b = std::max(edges[e].first, edges[e].second);
            if (a == 0 && (b == 1 || b == 2)) {
                UnfoldingFilter<Mask> f(num_edges, std::set<int>{e});
                dd.zddSubset(f);
                dd.zddReduce();
            }
        }
    } else {
        // split forests, as spanning trees whose only rim edge is the one from the third corner to
        // p: the corner q is then joined through the interior to p or to the third corner (so
        // "--split 1,2" and "--split 0,2" are the same family). Which two corners the interior
        // path joins has to be read from each forest. This mode is exploratory: it tests interior
        // vertices only, inside each piece, and has no brute-force check behind it.
        const int third = 3 - split_p - split_q;
        std::set<int> out;
        for (int e = 0; e < num_edges; ++e) {
            int a = edges[e].first, b = edges[e].second;
            if (a >= 3 || b >= 3) continue;
            if ((a == third && b == split_p) || (b == third && a == split_p)) {
                UnfoldingFilter<Mask> f(num_edges, std::set<int>{e});
                dd.zddSubset(f);
                dd.zddReduce();
            } else {
                out.insert(e);
            }
        }
        ExcludeEdges ex(num_edges, out);
        dd.zddSubset(ex);
        dd.zddReduce();
    }
    const std::string rooted = dd.zddCardinality();

    // faces and edges of the cap, for the path of faces between two overlapping faces
    int num_faces = 0;
    for (int v = 0; v < t.n; ++v)
        for (int f : t.face[v]) num_faces = std::max(num_faces, f + 1);
    std::vector<std::set<int>> face_edges(num_faces);
    std::vector<std::vector<int>> edge_faces(num_edges);
    for (int v = 0; v < t.n; ++v)
        for (size_t k = 0; k < t.face[v].size(); ++k) {
            face_edges[t.face[v][k]].insert(t.edge[v][k]);
            face_edges[t.face[v][k]].insert(t.edge[v][(k + 1) % t.edge[v].size()]);
        }
    for (int f = 0; f < num_faces; ++f)
        for (int e : face_edges[f]) edge_faces[e].push_back(f);
    auto dual_path = [&](const std::vector<char>& cut, int A, int B, std::vector<int>& pf, std::vector<int>& pe) {
        std::vector<int> from(num_faces, -2), via(num_faces, -1), todo{A};
        from[A] = -1;
        for (size_t i = 0; i < todo.size() && from[B] == -2; ++i) {
            int f = todo[i];
            for (int e : face_edges[f]) {
                if (cut[e]) continue;
                for (int g : edge_faces[e])
                    if (g != f && from[g] == -2) {
                        from[g] = f;
                        via[g] = e;
                        todo.push_back(g);
                    }
            }
        }
        pf.clear();
        pe.clear();
        if (from[B] == -2) return false;
        for (int f = B; f != -1; f = from[f]) {
            pf.push_back(f);
            if (via[f] >= 0) pe.push_back(via[f]);
        }
        std::reverse(pf.begin(), pf.end());
        std::reverse(pe.begin(), pe.end());
        return true;
    };
    std::ofstream paths_out(out_dir + "/paths.jsonl");
    std::set<std::vector<int>> seen_paths;
    long paths_applied = 0;

    Model model(t, tol, max_tracked);
    std::mt19937_64 rng(seed);
    const std::vector<int> rim{0, 1, 2};
    std::ofstream cl(out_dir + "/clauses.jsonl"), valid_out(out_dir + "/nonoverlapping.jsonl");
    std::set<std::string> seen;
    long rounds = 0, drawn = 0, clauses_applied = 0, exact_removed = 0, valid_found = 0;
    std::string remaining = rooted;
    bool stopped_valid = false;
    while (rounds < max_rounds) {
        Counts k = count_nodes(dd);
        if (k.of(dd.root()) <= 0) break;
        ++rounds;
        std::vector<Clause> todo;
        std::vector<std::vector<int>> todo_paths;
        std::vector<std::vector<char>> exact;
        for (int b = 0; b < batch; ++b) {
            std::vector<char> cut = draw(dd, k, num_edges, rng);
            ++drawn;
            std::vector<int> parent, lead2;
            if (!model.forest(cut, edges, parent, split ? &lead2 : nullptr)) { std::cerr << "a drawn set is not a spanning forest\n"; return 1; }
            std::vector<Clause> cs;
            std::vector<std::array<int, 3>> pairs;
            const bool overlaps = model.analyse(parent, cs, &pairs, split ? &lead2 : nullptr);
            if (split) cs.clear();  // BranchFilter speaks of rooted forests only; use paths
            if (!overlaps) {
                if (std::find(exact.begin(), exact.end(), cut) != exact.end()) continue;
                ++valid_found;
                valid_out << "{\"parent\": [";
                for (int v = 0; v < t.n; ++v) valid_out << (v ? ", " : "") << parent[v];
                valid_out << "], \"cut_edges\": [";
                bool first = true;
                for (int e = 0; e < num_edges; ++e)
                    if (cut[e]) { valid_out << (first ? "" : ", ") << e; first = false; }
                valid_out << "]}" << std::endl;
                if (valid_found >= all_valid) { stopped_valid = true; break; }
                exact.push_back(cut);
                continue;
            }
            // the shortest path of glued faces between two overlapping faces
            std::vector<int> bf, be, pf, pe;
            for (const auto& pr : pairs)
                if (dual_path(cut, pr[1], pr[2], pf, pe) && (be.empty() || pe.size() < be.size())) bf = pf, be = pe;
            const bool use_path = !be.empty() && (cs.empty() || (int)be.size() <= path_max);
            if (use_path) {
                std::vector<int> key = be;
                std::sort(key.begin(), key.end());
                if (seen_paths.insert(key).second) {
                    todo_paths.push_back(key);
                    paths_out << "{\"faces\": [";
                    for (size_t i = 0; i < bf.size(); ++i) paths_out << (i ? ", " : "") << bf[i];
                    paths_out << "], \"edges\": [";
                    for (size_t i = 0; i < be.size(); ++i) paths_out << (i ? ", " : "") << be[i];
                    paths_out << "]}\n";
                }
            }
            if (cs.empty() && !use_path) { exact.push_back(cut); continue; }
            for (int i = 0; i < (int)cs.size() && i < per_sample; ++i)
                if (seen.insert(cs[i].key()).second) todo.push_back(cs[i]);
        }
        if (stopped_valid) break;
        for (const Clause& c : todo) {
            BranchFilter<false> bf(G, c.v, rim, c.X, c.tracked, c.pattern);
            dd.zddSubset(bf);
            dd.zddReduce();
            cl << c.json() << "\n";
            ++clauses_applied;
        }
        for (const auto& key : todo_paths) {
            UnfoldingFilter<Mask> f(num_edges, std::set<int>(key.begin(), key.end()));
            dd.zddSubset(f);
            dd.zddReduce();
            ++paths_applied;
        }
        for (const auto& cut : exact) {
            std::set<int> rest;
            for (int e = 0; e < num_edges; ++e)
                if (!cut[e]) rest.insert(e);
            UnfoldingFilter<Mask> f(num_edges, rest);
            dd.zddSubset(f);
            dd.zddReduce();
            ++exact_removed;
        }
        if (todo.empty() && exact.empty() && todo_paths.empty()) { std::cerr << "no progress\n"; return 1; }
        if (!quiet && (rounds % 50 == 0 || rounds < 5)) {
            std::cerr << "round " << rounds << "  clauses " << clauses_applied << "  paths " << paths_applied << "  left " << dd.zddCardinality()
                      << "  nodes " << dd.size() << "  " << secs() << " s" << std::endl;
        }
    }
    remaining = dd.zddCardinality();
    cl.close();
    std::ostringstream js;
    js << "{\"vertices\": " << t.n << ", \"edges\": " << num_edges << ", \"rooted_forests\": \"" << rooted << "\""
       << ", \"remaining\": \"" << remaining << "\", \"rounds\": " << rounds << ", \"drawn\": " << drawn
       << ", \"clauses\": " << clauses_applied << ", \"paths\": " << paths_applied << ", \"removed_one_by_one\": " << exact_removed
       << ", \"nonoverlapping_found\": " << valid_found << ", \"stopped_at_nonoverlapping\": " << (stopped_valid ? "true" : "false")
       << ", \"tol\": " << tol << ", \"max_tracked\": " << max_tracked << ", \"seconds\": " << secs() << "}";
    std::ofstream(out_dir + "/summary.json") << js.str() << "\n";
    std::cout << js.str() << std::endl;
    return 0;
}
