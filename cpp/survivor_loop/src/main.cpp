// ============================================================================
// survivor_loop: remove overlapping rooted forests by learning from the ones that are left.
//
// The ZDD of the rooted forests of the cap (spanning trees of the template graph containing the
// rim edges 0-1 and 0-2) is built once and kept in memory. Then, round after round:
//   1. draw forests uniformly at random from the ZDD (the "survivors": forests that contain none
//      of the recorded overlapping paths yet);
//   2. unfold the whole cap along each drawn forest (137 faces, glued along the uncut edges),
//      test every pair of faces for overlapping interiors, and take the overlapping pair whose
//      path in the glued tree has the fewest faces. That path is a minimal overlapping path (an
//      overlapping pair inside it would have a shorter tree path), and it overlaps;
//   3. remove from the ZDD every forest that contains one of the new paths (all its edges glued),
//      with the same filter as CountingNonoverlappingUnfoldings (UnfoldingFilter).
// The loop stops when no forest is left, or when a drawn forest has no overlapping pair (a
// nonoverlapping unfolding at this squeeze and precision), or after the given number of rounds.
//
// The spanning tree ZDD (SpanningTree), the filter (UnfoldingFilter) and TdZdd are used as they
// are from CountingNonoverlappingUnfoldings (third_party/, read only, compiled into this binary).
//
// Usage:
//   survivor_loop --mesh data/template/mesh.txt --grh data/template/polyhedron.grh
//                 --edge-sets <initial edge_sets.jsonl> --squeeze-log2 K --prec P
//                 --out-dir DIR [--rounds R] [--batch B] [--per-sample M] [--seed S]
// Outputs in DIR: paths.jsonl (new paths, exact.jsonl form), edge_sets.jsonl (initial lines and
// new paths), log.jsonl (one line per round), summary.json, and nonoverlapping.json if found.
// ============================================================================
#include <sys/resource.h>

#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <vector>

#include <tdzdd/DdStructure.hpp>
#include <tdzdd/util/Graph.hpp>

#include "BigUInt.hpp"
#include "SpanningTree.hpp"
#include "UnfoldingFilter.hpp"
#include "branch_filter.hpp"
#include "unfold.hpp"

namespace {

using Mask = BigUInt<4>;  // up to 256 edges
using EdgeSet = std::vector<int>;

std::vector<EdgeSet> read_edge_sets(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open " + path);
    std::vector<EdgeSet> out;
    std::string line;
    while (std::getline(in, line)) {
        size_t a = line.find('['), b = line.find(']');
        if (a == std::string::npos || b == std::string::npos) continue;
        std::stringstream ss(line.substr(a + 1, b - a - 1));
        std::string tok;
        EdgeSet e;
        while (std::getline(ss, tok, ',')) e.push_back(std::stoi(tok));
        std::sort(e.begin(), e.end());
        if (!e.empty()) out.push_back(e);
    }
    return out;
}

std::string edge_set_json(const EdgeSet& e) {
    std::ostringstream os;
    os << "{\"edges\": [";
    for (size_t i = 0; i < e.size(); ++i) os << (i ? ", " : "") << e[i];
    os << "]}";
    return os.str();
}

// Minimal readers for the flat JSON lines written by durer.firstorder.
int json_int(const std::string& line, const std::string& key) {
    size_t p = line.find("\"" + key + "\": ");
    if (p == std::string::npos) throw std::runtime_error("missing key " + key);
    return std::stoi(line.substr(p + key.size() + 4));
}
std::vector<int> json_list(const std::string& line, const std::string& key) {
    size_t p = line.find("\"" + key + "\": [");
    if (p == std::string::npos) throw std::runtime_error("missing key " + key);
    size_t a = p + key.size() + 5, b = line.find(']', a);
    std::vector<int> out;
    std::stringstream ss(line.substr(a, b - a));
    std::string tok;
    while (std::getline(ss, tok, ',')) if (tok.find_first_not_of(" ") != std::string::npos) out.push_back(std::stoi(tok));
    return out;
}
std::string json_str(const std::string& line, const std::string& key) {
    size_t p = line.find("\"" + key + "\": \"");
    if (p == std::string::npos) return "";
    size_t a = p + key.size() + 5, b = line.find('"', a);
    return line.substr(a, b - a);
}

struct BranchCase {
    int v, A, B;
    std::vector<int> X, tracked, pattern;
    std::string line;
};

long peak_rss_mb() {
    struct rusage ru;
    getrusage(RUSAGE_SELF, &ru);
#ifdef __APPLE__
    return ru.ru_maxrss / (1024 * 1024);
#else
    return ru.ru_maxrss / 1024;
#endif
}

// Number of sets below every node of the ZDD, in double (enough for sampling proportions).
struct Counts {
    std::vector<std::vector<double>> c;  // c[row][col]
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

// Draw one set uniformly: returns the selected (cut) edges as a 0/1 vector over edge ids.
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

struct Found {
    std::vector<int> faces;   // the path, faces[0] < faces.back()
    EdgeSet glued;            // edges glued along the path
    double depth_log2;
    // The enclosed-subtree clause (see generalize()): the edges that, when all glued, force the
    // same enclosed subtrees and hence the same development of the pair.
    EdgeSet clause;
    std::string kind;          // "edge" or "vertex": what the two end faces share
    int shared = -1;           // the shared edge id or vertex
    std::vector<int> subtree_sizes;
};

struct SampleResult {
    std::vector<Found> paths;   // shortest overlapping tree paths (up to per_sample)
    long long overlapping_pairs = 0;
    long long ambiguous_pairs = 0;
    int shortest = 0;
};

class Unfolder {
public:
    Unfolder(const Mesh& m, const Cap& cap, int num_edges) : m_(m), cap_(cap), num_edges_(num_edges) {
        const int n = (int)m.X.size();
        inc_.assign(n, {});
        for (int e = 0; e < num_edges; ++e) {
            auto [u, v] = m.edges[e];
            inc_[u].push_back({e, v});
            inc_[v].push_back({e, u});
            if (u < 3 && v < 3) rim_edge_.insert(e);
        }
        build_fans();
    }

    // Unfold the cap along the forest given by cut[] and find its overlapping pairs.
    SampleResult examine(const std::vector<char>& cut, int per_sample) {
        const int nf = (int)m_.faces.size();
        std::vector<Placed> P(nf);
        std::vector<int> parent(nf, -1), depth(nf, -1), parent_edge(nf, -1);
        std::vector<int> order;
        place_base(cap_, 0, P[0]);
        depth[0] = 0;
        order.push_back(0);
        int glued = 0;
        for (size_t qi = 0; qi < order.size(); ++qi) {
            const int f = order[qi];
            for (int k = 0; k < 3; ++k) {
                const Transition& t = cap_.F[f].tr[k];
                if (t.g < 0 || cut[t.edge]) continue;
                if (depth[t.g] >= 0) continue;
                place_next(cap_, P[f], k, P[t.g]);
                depth[t.g] = depth[f] + 1;
                parent[t.g] = f;
                parent_edge[t.g] = t.edge;
                order.push_back(t.g);
                ++glued;
            }
        }
        if ((int)order.size() != nf || glued != nf - 1)
            throw std::runtime_error("the uncut edges do not form a spanning tree of the faces");

        SampleResult res;
        struct Pair { int len, a, b; double depth; };
        std::vector<Pair> pairs;
        for (int a = 0; a < nf; ++a) {
            for (int b = a + 1; b < nf; ++b) {
                if (parent[a] == b || parent[b] == a) continue;  // glued neighbors
                double d = NAN;
                Verdict v = overlap(P[a], P[b], &d);
                if (v == Verdict::Ambiguous) { ++res.ambiguous_pairs; continue; }
                if (v != Verdict::Yes) continue;
                ++res.overlapping_pairs;
                pairs.push_back({tree_len(a, b, parent, depth), a, b, d});
            }
        }
        std::sort(pairs.begin(), pairs.end(), [](const Pair& x, const Pair& y) {
            return std::tie(x.len, x.a, x.b) < std::tie(y.len, y.a, y.b);
        });
        if (!pairs.empty()) res.shortest = pairs[0].len;
        for (const Pair& p : pairs) {
            if ((int)res.paths.size() >= per_sample) break;
            Found fd;
            fd.faces = tree_path(p.a, p.b, parent, depth);  // starts at a < b
            for (size_t i = 1; i < fd.faces.size(); ++i) {
                const int u = fd.faces[i - 1], w = fd.faces[i];
                fd.glued.push_back(parent[w] == u ? parent_edge[w] : parent_edge[u]);
            }
            std::sort(fd.glued.begin(), fd.glued.end());
            fd.depth_log2 = p.depth;
            generalize(cut, p.a, p.b, fd);
            res.paths.push_back(fd);
        }
        return res;
    }

    // Do faces a and b overlap when the cap is unfolded along the forest cut[]?
    Verdict pair_verdict(const std::vector<char>& cut, int a, int b) {
        const int nf = (int)m_.faces.size();
        std::vector<int> par(nf, -2), slot(nf, -1);
        std::vector<int> q{a};
        par[a] = -1;
        for (size_t i = 0; i < q.size(); ++i) {
            const int f = q[i];
            for (int k = 0; k < 3; ++k) {
                const Transition& t = cap_.F[f].tr[k];
                if (t.g < 0 || cut[t.edge] || par[t.g] != -2) continue;
                par[t.g] = f;
                slot[t.g] = k;
                q.push_back(t.g);
            }
        }
        if (par[b] == -2) throw std::runtime_error("forest does not connect the pair");
        std::vector<int> path;
        for (int f = b; f != -1; f = par[f]) path.push_back(f);
        std::reverse(path.begin(), path.end());
        std::vector<Placed> pl(path.size());
        place_base(cap_, path[0], pl[0]);
        for (size_t i = 1; i < path.size(); ++i) place_next(cap_, pl[i - 1], slot[path[i]], pl[i]);
        return overlap(pl[0], pl.back(), nullptr);
    }

    // The branch condition of BranchFilter, computed directly from the forest (to test the spec).
    bool branch_condition(const std::vector<char>& cut, int v, const std::vector<int>& X,
                          const std::vector<int>& tracked, const std::vector<int>& pattern = {}) const {
        std::vector<int> parent_edge;
        std::vector<std::vector<int>> children;
        root_forest(cut, parent_edge, children);
        std::set<int> Xs(X.begin(), X.end());
        if (v < 3 || Xs.count(parent_edge[v])) return false;
        std::set<int> W;
        for (int c : children[v])
            if (Xs.count(parent_edge[c]))
                for (int u : descendants(c, children)) W.insert(u);
        for (size_t i = 0; i < tracked.size(); ++i) {
            const bool want = pattern.empty() ? (i + 1 == tracked.size()) : (pattern[i] != 0);
            if ((W.count(tracked[i]) > 0) != want) return false;
        }
        return true;
    }

    // Check a clause on random forests: draw `count` forests uniformly among the rooted forests in
    // which every edge of the clause is glued (Wilson's algorithm on the graph with the rim
    // contracted and the clause edges deleted), and test the pair a, b along each forest's tree
    // path. Returns the number of forests in which the pair overlaps (should be all).
    int validate(const EdgeSet& clause, int a, int b, int count, std::mt19937_64& rng, int* ambiguous) {
        const int n = (int)m_.X.size();
        std::vector<char> banned(num_edges_, 0);
        for (int e : clause) banned[e] = 1;
        auto node = [](int v) { return v < 3 ? 0 : v; };  // rim contracted to 0
        int yes = 0;
        for (int it = 0; it < count; ++it) {
            std::vector<char> in_tree(n, 0), cut(num_edges_, 0);
            std::vector<int> next_edge(n, -1);
            in_tree[0] = 1;
            for (int start = 3; start < n; ++start) {
                int u = start;
                while (!in_tree[node(u)]) {
                    // random allowed edge at u (u is never a rim vertex here)
                    std::vector<std::pair<int, int>> opts;
                    for (auto [e, x] : inc_[u])
                        if (!banned[e] && !rim_edge_.count(e)) opts.push_back({e, x});
                    if (opts.empty()) throw std::runtime_error("clause isolates a vertex");
                    auto [e, x] = opts[rng() % opts.size()];
                    next_edge[u] = e;
                    u = x < 3 ? 0 : x;
                }
                u = start;
                while (!in_tree[node(u)]) {
                    in_tree[u] = 1;
                    const int e = next_edge[u];
                    cut[e] = 1;
                    auto [p, q] = m_.edges[e];
                    const int x = p == u ? q : p;
                    u = x < 3 ? 0 : x;
                }
            }
            for (int e : rim_edge_) {
                auto [p, q] = m_.edges[e];
                if (p == 0 || q == 0) cut[e] = 1;  // rim edges 0-1 and 0-2
            }
            // tree path from a to b over glued edges
            const int nf = (int)m_.faces.size();
            std::vector<int> par(nf, -2), slot(nf, -1);
            std::vector<int> q{a};
            par[a] = -1;
            for (size_t i = 0; i < q.size(); ++i) {
                const int f = q[i];
                for (int k = 0; k < 3; ++k) {
                    const Transition& t = cap_.F[f].tr[k];
                    if (t.g < 0 || cut[t.edge] || par[t.g] != -2) continue;
                    par[t.g] = f;
                    slot[t.g] = k;
                    q.push_back(t.g);
                }
            }
            if (par[b] == -2) throw std::runtime_error("validation forest does not connect the pair");
            std::vector<int> path;
            for (int f = b; f != -1; f = par[f]) path.push_back(f);
            std::reverse(path.begin(), path.end());
            std::vector<Placed> pl(path.size());
            place_base(cap_, path[0], pl[0]);
            for (size_t i = 1; i < path.size(); ++i) place_next(cap_, pl[i - 1], slot[path[i]], pl[i]);
            double d = NAN;
            Verdict v = overlap(pl[0], pl.back(), &d);
            if (v == Verdict::Yes) ++yes;
            if (v == Verdict::Ambiguous && ambiguous) ++*ambiguous;
        }
        return yes;
    }

    // Recompute the path from its own base face and write it in the exact.jsonl form.
    std::string record(const Found& fd, long squeeze_log2) {
        std::vector<Placed> path(fd.faces.size());
        place_base(cap_, fd.faces[0], path[0]);
        for (size_t i = 1; i < fd.faces.size(); ++i) {
            int slot = -1;
            for (int k = 0; k < 3; ++k)
                if (cap_.F[path[i - 1].face].tr[k].g == fd.faces[i]) slot = k;
            place_next(cap_, path[i - 1], slot, path[i]);
        }
        double d = NAN;
        Verdict v = overlap(path[0], path.back(), &d);
        std::ostringstream os;
        os << "{\"schema_version\": 1, \"record_type\": \"partial_unfolding\", \"base_pair\": {\"base_face\": "
           << fd.faces[0] << ", \"base_edge\": " << path[1].edge_in << "}, \"symmetric_used\": false, \"faces\": [";
        for (size_t i = 0; i < path.size(); ++i) {
            const Placed& p = path[i];
            char buf[256];
            std::snprintf(buf, sizeof buf,
                          "{\"face_id\": %d, \"gon\": 3, \"edge_id\": %d, \"x\": %.17g, \"y\": %.17g, \"angle_deg\": %.17g}",
                          p.face, i == 0 ? path[1].edge_in : p.edge_in, (p.x[0] + p.x[1] + p.x[2]) / 3.0,
                          (p.y[0] + p.y[1] + p.y[2]) / 3.0,
                          std::atan2(p.alpha.im.d(), p.alpha.re.d()) * 180.0 / M_PI);
            os << (i ? ", " : "") << buf;
        }
        os << "], \"overlap\": {\"kind\": \"" << (v == Verdict::Yes ? "face-face" : "recheck-failed")
           << "\", \"with_face_index\": 0";
        if (std::isfinite(d)) os << ", \"depth_log2\": " << d;
        os << "}, \"numeric\": {\"prec_bits\": " << g_prec << ", \"squeeze_log2\": " << -squeeze_log2
           << "}, \"found_by\": \"survivor_loop\"}";
        if (v != Verdict::Yes) recheck_failures_++;
        return os.str();
    }

    long long recheck_failures_ = 0;

private:
    std::vector<std::vector<std::pair<int, int>>> inc_;  // vertex -> (edge, other vertex)
    std::set<int> rim_edge_;
    struct Fan {
        std::vector<int> faces;  // counterclockwise around the vertex
        std::vector<int> edges;  // edges[i] is between faces[i] and faces[i+1] (cyclic if closed)
        bool cyclic = true;
    };
    std::vector<Fan> fans_;

    void build_fans() {
        const int n = (int)m_.X.size();
        fans_.assign(n, {});
        for (int v = 0; v < n; ++v) {
            int f0 = -1;
            for (int f = 0; f < (int)m_.faces.size() && f0 < 0; ++f)
                for (int j = 0; j < 3; ++j)
                    if (m_.faces[f].v[j] == v) f0 = f;
            auto ccw = [&](int f, int* edge) {  // next face counterclockwise around v, and the edge
                const MeshFace& mf = m_.faces[f];
                int j = 0;
                while (mf.v[j] != v) ++j;
                const int k = (j + 2) % 3;
                *edge = mf.edge[k];
                return mf.nbr[k];
            };
            auto cw = [&](int f) {
                const MeshFace& mf = m_.faces[f];
                int j = 0;
                while (mf.v[j] != v) ++j;
                return mf.nbr[j];
            };
            Fan& fan = fans_[v];
            if (v < 3) {  // rim corner: a linear fan; go clockwise to its first face
                fan.cyclic = false;
                while (cw(f0) >= 0) f0 = cw(f0);
            }
            int f = f0;
            for (int guard = 0; guard < 1000; ++guard) {
                fan.faces.push_back(f);
                int e;
                const int g = ccw(f, &e);
                if (g < 0) break;            // reached the rim (linear fan)
                fan.edges.push_back(e);
                if (g == f0) break;          // closed
                f = g;
            }
        }
    }

    // Rooted structure of the forest: parent edge of every interior vertex (towards the rim).
    void root_forest(const std::vector<char>& cut, std::vector<int>& parent_edge,
                     std::vector<std::vector<int>>& children) const {
        const int n = (int)m_.X.size();
        parent_edge.assign(n, -1);
        children.assign(n, {});
        std::vector<char> seen(n, 0);
        std::vector<int> q{0, 1, 2};
        seen[0] = seen[1] = seen[2] = 1;
        for (size_t i = 0; i < q.size(); ++i) {
            const int u = q[i];
            for (auto [e, x] : inc_[u]) {
                if (!cut[e] || rim_edge_.count(e) || seen[x]) continue;
                seen[x] = 1;
                parent_edge[x] = e;
                children[u].push_back(x);
                q.push_back(x);
            }
        }
        for (int u = 0; u < n; ++u)
            if (!seen[u]) throw std::runtime_error("cut edges do not reach every vertex from the rim");
    }

    std::vector<int> descendants(int w, const std::vector<std::vector<int>>& children) const {
        std::vector<int> out{w};
        for (size_t i = 0; i < out.size(); ++i)
            for (int c : children[out[i]]) out.push_back(c);
        return out;
    }

    // Edges with exactly one endpoint in S, except `skip`.
    void add_boundary(const std::vector<int>& S, int skip, std::set<int>& out) const {
        std::set<int> inS(S.begin(), S.end());
        for (int u : S)
            for (auto [e, x] : inc_[u])
                if (!inS.count(x) && e != skip) out.insert(e);
    }

    // Replace the overlapping tree path between faces a and b by the clause that fixes the
    // subtrees it encloses. In every rooted forest where the clause's edges are all glued, the
    // subtrees hanging from the same edges have the same vertex sets, the tree path between a and
    // b goes around them in the same way (it is isotopic to fd.faces in the cap minus its
    // vertices), and so a and b are developed exactly as here: they overlap.
    //   shared edge e (cut): S = subtree below e; clause = (edges leaving S) minus e.
    //   shared vertex v: the faces around v from a to b on the side without v's parent edge;
    //     clause = (uncut edges at v on that side) + for every cut edge at v on that side, the
    //     edges leaving the subtree below it, minus that edge.
    void generalize(const std::vector<char>& cut, int a, int b, Found& fd) const {
        std::vector<int> parent_edge;
        std::vector<std::vector<int>> children;
        root_forest(cut, parent_edge, children);
        std::set<int> va(m_.faces[a].v, m_.faces[a].v + 3), shared;
        for (int j = 0; j < 3; ++j)
            if (va.count(m_.faces[b].v[j])) shared.insert(m_.faces[b].v[j]);
        std::set<int> clause;
        auto child_of = [&](int e) {  // the endpoint below the cut edge e
            auto [p, q] = m_.edges[e];
            if (parent_edge[p] == e) return p;
            if (parent_edge[q] == e) return q;
            throw std::runtime_error("cut edge without a child endpoint");
        };
        if (shared.size() == 2) {
            const int x = *shared.begin(), y = *shared.rbegin();
            int e = -1;
            for (auto [ee, z] : inc_[x])
                if (z == y) e = ee;
            if (!cut[e]) throw std::runtime_error("faces sharing a glued edge cannot overlap");
            std::vector<int> S = descendants(child_of(e), children);
            add_boundary(S, e, clause);
            fd.kind = "edge";
            fd.shared = e;
            fd.subtree_sizes = {(int)S.size()};
        } else if (shared.size() == 1) {
            const int v = *shared.begin();
            const Fan& fan = fans_[v];
            const int d = (int)fan.faces.size();
            int ia = -1, ib = -1;
            for (int i = 0; i < d; ++i) {
                if (fan.faces[i] == a) ia = i;
                if (fan.faces[i] == b) ib = i;
            }
            // The two sides: edges crossed going counterclockwise from a to b, or from b to a.
            auto side = [&](int from, int to) {
                std::vector<int> es;
                if (fan.cyclic) {
                    for (int i = from; i != to; i = (i + 1) % d) es.push_back(fan.edges[i]);
                } else if (from < to) {
                    for (int i = from; i < to; ++i) es.push_back(fan.edges[i]);
                } else {
                    return std::vector<int>{-1};  // passes the rim: not a side
                }
                return es;
            };
            std::vector<int> s1 = side(ia, ib), s2 = side(ib, ia);
            const int pe = v < 3 ? -2 : parent_edge[v];
            auto has = [&](const std::vector<int>& es, int e) { return std::find(es.begin(), es.end(), e) != es.end(); };
            const std::vector<int>* sec = nullptr;
            if (v < 3) sec = has(s1, -1) ? &s2 : &s1;
            else sec = has(s1, pe) ? &s2 : &s1;
            if (has(*sec, pe) || has(*sec, -1)) throw std::runtime_error("no side without the parent edge");
            for (int e : *sec) {
                if (!cut[e]) {
                    clause.insert(e);
                } else {
                    std::vector<int> S = descendants(child_of(e), children);
                    add_boundary(S, e, clause);
                    fd.subtree_sizes.push_back((int)S.size());
                }
            }
            fd.kind = "vertex";
            fd.shared = v;
        } else {
            fd.kind = "path";
            fd.clause = fd.glued;
            return;
        }
        for (int e : clause)
            if (cut[e]) throw std::runtime_error("clause contains a cut edge");
        fd.clause.assign(clause.begin(), clause.end());
    }
    const Mesh& m_;
    const Cap& cap_;
    int num_edges_;

    static int tree_len(int a, int b, const std::vector<int>& parent, const std::vector<int>& depth) {
        int n = 1;
        while (a != b) {
            if (depth[a] >= depth[b]) a = parent[a]; else b = parent[b];
            ++n;
        }
        return n;
    }

    static std::vector<int> tree_path(int a, int b, const std::vector<int>& parent, const std::vector<int>& depth) {
        std::vector<int> up, down;
        while (a != b) {
            if (depth[a] >= depth[b]) { up.push_back(a); a = parent[a]; }
            else { down.push_back(b); b = parent[b]; }
        }
        up.push_back(a);
        up.insert(up.end(), down.rbegin(), down.rend());
        return up;
    }
};

// All sets of the ZDD as 0/1 vectors over the edge ids (only for small ZDDs).
std::vector<std::vector<char>> enumerate_sets(const tdzdd::DdStructure<2>& dd, int num_edges) {
    std::vector<std::vector<char>> out;
    for (tdzdd::DdStructure<2>::const_iterator it = dd.begin(); it != dd.end(); ++it) {
        std::vector<char> cut(num_edges, 0);
        for (int level : *it) cut[num_edges - level] = 1;
        out.push_back(cut);
    }
    return out;
}

void apply_filters(tdzdd::DdStructure<2>& dd, const std::vector<EdgeSet>& sets, int num_edges) {
    for (const EdgeSet& e : sets) {
        UnfoldingFilter<Mask> filter(num_edges, std::set<int>(e.begin(), e.end()));
        dd.zddSubset(filter);
        dd.zddReduce();
    }
}

}  // namespace

int main(int argc, char** argv) {
    std::string mesh_path, grh_path, sets_path, out_dir;
    long K = 0, prec = 0;
    long rounds = 1000000;
    int batch = 1, per_sample = 1;
    bool use_clauses = false;  // --clauses: experimental, weaker than paths (see docs/search.md 9)
    long validate_first = 0;
    int validate_count = 20;
    std::string branch_path;
    int validate_filters = 0, validate_every = 1, mc_samples = 0;
    bool validate_base = false;  // check each case on the ZDD as it was before any branch filter
    bool validate_only = false;  // check the cases without removing them
    std::string dump_path;       // write every remaining forest (its cut edges) to this file
    std::string samples_path;    // write forests drawn uniformly from what remains to this file
    long samples_count = 0;
    long selftest_branch = 0;    // compare random branch filters with a direct count over all forests
    unsigned long long seed = 20261128ULL;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto val = [&]() -> std::string {
            if (i + 1 >= argc) { std::cerr << "missing value for " << a << "\n"; std::exit(2); }
            return argv[++i];
        };
        if (a == "--mesh") mesh_path = val();
        else if (a == "--grh") grh_path = val();
        else if (a == "--edge-sets") sets_path = val();
        else if (a == "--squeeze-log2") K = std::stol(val());
        else if (a == "--prec") prec = std::stol(val());
        else if (a == "--out-dir") out_dir = val();
        else if (a == "--rounds") rounds = std::stol(val());
        else if (a == "--batch") batch = std::stoi(val());
        else if (a == "--per-sample") per_sample = std::stoi(val());
        else if (a == "--seed") seed = std::stoull(val());
        else if (a == "--clauses") use_clauses = true;
        else if (a == "--validate") validate_first = std::stol(val());
        else if (a == "--validate-count") validate_count = std::stoi(val());
        else if (a == "--branch-filters") branch_path = val();
        else if (a == "--validate-filters") validate_filters = std::stoi(val());
        else if (a == "--validate-every") validate_every = std::stoi(val());
        else if (a == "--mc-samples") mc_samples = std::stoi(val());
        else if (a == "--validate-base") validate_base = true;
        else if (a == "--validate-only") { validate_only = true; validate_base = true; }
        else if (a == "--dump") dump_path = val();
        else if (a == "--dump-samples") { samples_count = std::stol(val()); samples_path = val(); }
        else if (a == "--selftest-branch") selftest_branch = std::stol(val());
        else { std::cerr << "unknown argument " << a << "\n"; return 2; }
    }
    if (mesh_path.empty() || grh_path.empty() || sets_path.empty() || out_dir.empty() || prec < 640) {
        std::cerr << "usage: survivor_loop --mesh M --grh G --edge-sets E --squeeze-log2 K --prec P(>=640) --out-dir D\n";
        return 2;
    }
    set_precision(prec);
    auto t0 = std::chrono::steady_clock::now();
    auto secs = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };

    Mesh m = read_mesh(mesh_path);
    Cap cap = build_cap(m, K);
    const int num_edges = (int)m.edges.size();
    if (num_edges > 256) { std::cerr << "more than 256 edges\n"; return 2; }

    tdzdd::MessageHandler::showMessages(false);
    tdzdd::Graph G;
    G.readEdges(grh_path);
    if (G.edgeSize() != num_edges) { std::cerr << "edge count mismatch\n"; return 1; }
    for (int i = 0; i < num_edges; ++i) {
        const auto& e = G.edgeInfo(i);
        std::set<std::string> a{G.vertexName(e.v1), G.vertexName(e.v2)};
        std::set<std::string> b{std::to_string(m.edges[i].first), std::to_string(m.edges[i].second)};
        if (a != b) { std::cerr << "edge " << i << " of the ZDD is not edge " << i << " of the mesh\n"; return 1; }
    }

    SpanningTree ST(G);
    tdzdd::DdStructure<2> dd(ST, false);
    dd.zddReduce();
    const std::string all_trees = dd.zddCardinality();

    std::vector<EdgeSet> initial = read_edge_sets(sets_path);
    apply_filters(dd, initial, num_edges);
    std::set<EdgeSet> known(initial.begin(), initial.end());

    // Heavy-vertex cases decided "overlap" by the first-order analysis (durer.firstorder).
    long long branch_applied = 0, branch_checked = 0, branch_forests = 0, branch_fail_overlap = 0,
              branch_fail_condition = 0, branch_ambiguous = 0;
    if (!branch_path.empty()) {
        std::ifstream bin(branch_path);
        if (!bin) { std::cerr << "cannot open " << branch_path << "\n"; return 1; }
        std::vector<BranchCase> cases;
        std::string line;
        while (std::getline(bin, line)) {
            const std::string decided = json_str(line, "decided");
            if (line.empty() || (!decided.empty() && decided != "overlap")) continue;
            std::vector<int> pat;
            if (line.find("\"pattern\": [") != std::string::npos) pat = json_list(line, "pattern");
            cases.push_back({json_int(line, "v"), json_int(line, "A"), json_int(line, "B"), json_list(line, "X"),
                             json_list(line, "tracked"), pat, line});
        }
        std::ofstream blog(out_dir + "/branch_log.jsonl");
        const tdzdd::DdStructure<2> base_dd = dd;  // before any branch filter
        Unfolder bunf(m, cap, num_edges);
        std::mt19937_64 brng(seed ^ 0x5bd1e995ULL);
        const std::vector<int> rim{0, 1, 2};
        for (size_t ci = 0; ci < cases.size(); ++ci) {
            const BranchCase& bc = cases[ci];
            int ok = -1, cond_ok = -1, amb = 0;
            std::string kept = "", mc_text = "";
            if (validate_only && ci % validate_every != 0) continue;
            if (validate_filters > 0 && ci % validate_every == 0) {
                tdzdd::DdStructure<2> keep = validate_base ? base_dd : dd;
                BranchFilter<true> kf(G, bc.v, rim, bc.X, bc.tracked, bc.pattern);
                keep.zddSubset(kf);
                keep.zddReduce();
                kept = keep.zddCardinality();
                ok = cond_ok = 0;
                if (mc_samples > 0) {  // frequency of the condition among forests drawn from dd
                    Counts dc = count_nodes(dd);
                    int hit = 0;
                    for (int r = 0; r < mc_samples; ++r)
                        if (bunf.branch_condition(draw(dd, dc, num_edges, brng), bc.v, bc.X, bc.tracked, bc.pattern)) ++hit;
                    mc_text = std::to_string(hit) + "/" + std::to_string(mc_samples);
                }
                if (kept != "0") {
                    Counts kc = count_nodes(keep);
                    for (int r = 0; r < validate_filters; ++r) {
                        std::vector<char> cut = draw(keep, kc, num_edges, brng);
                        if (bunf.branch_condition(cut, bc.v, bc.X, bc.tracked, bc.pattern)) ++cond_ok;
                        Verdict vv = bunf.pair_verdict(cut, bc.A, bc.B);
                        if (vv == Verdict::Yes) ++ok;
                        if (vv == Verdict::Ambiguous) ++amb;
                    }
                    ++branch_checked;
                    branch_forests += validate_filters;
                    branch_fail_overlap += validate_filters - ok - amb;
                    branch_fail_condition += validate_filters - cond_ok;
                    branch_ambiguous += amb;
                }
            }
            if (!validate_only) {
                BranchFilter<false> bf(G, bc.v, rim, bc.X, bc.tracked, bc.pattern);
                dd.zddSubset(bf);
                dd.zddReduce();
                ++branch_applied;
            }
            const bool report = (ci + 1) % 100 == 0 || ci + 1 == cases.size();
            if (report || ok >= 0) {
                blog << "{\"index\": " << ci << ", \"v\": " << bc.v << ", \"A\": " << bc.A << ", \"B\": " << bc.B
                     << ", \"kept_before\": \"" << kept << "\", \"mc\": \"" << mc_text << "\", \"overlap_ok\": " << ok << ", \"condition_ok\": " << cond_ok
                     << ", \"ambiguous\": " << amb << ", \"zdd_nodes\": " << dd.size() << ", \"seconds\": " << secs();
                if (report) blog << ", \"remaining\": \"" << dd.zddCardinality() << "\"";
                blog << "}\n";
                blog.flush();
            }
            if (report)
                std::cerr << "branch filters " << (ci + 1) << "/" << cases.size() << ": remaining " << dd.zddCardinality()
                          << ", ZDD " << dd.size() << " nodes, " << secs() << " s, " << peak_rss_mb() << " MB\n";
        }
    }

    std::ofstream paths_out(out_dir + "/paths.jsonl");
    std::ofstream sets_out(out_dir + "/edge_sets.jsonl");
    std::ofstream log_out(out_dir + "/log.jsonl");
    std::ofstream clauses_out(out_dir + "/clauses.jsonl");
    for (const EdgeSet& e : initial) sets_out << edge_set_json(e) << "\n";
    sets_out.flush();

    std::string remaining = dd.zddCardinality();
    std::cerr << "spanning trees of G: " << all_trees << "; after " << initial.size()
              << " initial lines: " << remaining << " (ZDD " << dd.size() << " nodes)\n";
    log_out << "{\"round\": 0, \"lines\": " << initial.size() << ", \"remaining\": \"" << remaining
            << "\", \"zdd_nodes\": " << dd.size() << ", \"seconds\": " << secs() << ", \"peak_rss_mb\": "
            << peak_rss_mb() << "}\n";
    log_out.flush();

    if (selftest_branch > 0) {
        // Exhaustive test of BranchFilter on this (small) graph: for random v, random sets X of
        // edges at v, random tracked vertices and patterns, the forests kept by BranchFilter<true>
        // and those removed by BranchFilter<false> must be exactly the forests for which the
        // condition, computed directly from the forest, holds.
        Unfolder tunf(m, cap, num_edges);
        std::mt19937_64 trng(seed ^ 0x1234567ULL);
        const std::vector<std::vector<char>> all = enumerate_sets(dd, num_edges);
        const int n = (int)m.X.size();
        const std::vector<int> rim{0, 1, 2};
        long long mismatches = 0, nonempty = 0;
        for (long it = 0; it < selftest_branch; ++it) {
            const int v = 3 + (int)(trng() % (unsigned long long)(n - 3));
            std::vector<int> at_v, X;
            for (int e = 0; e < num_edges; ++e)
                if (m.edges[e].first == v || m.edges[e].second == v) at_v.push_back(e);
            for (int e : at_v) if (trng() % 2) X.push_back(e);
            if (X.empty()) X.push_back(at_v[trng() % at_v.size()]);
            std::vector<int> pool;
            for (int u = 3; u < n; ++u) if (u != v) pool.push_back(u);
            std::shuffle(pool.begin(), pool.end(), trng);
            const int k = 1 + (int)(trng() % (unsigned long long)std::min<size_t>(4, pool.size()));
            std::vector<int> tracked(pool.begin(), pool.begin() + k), pattern(k);
            for (int i = 0; i < k; ++i) pattern[i] = (int)(trng() % 2);
            std::set<std::vector<char>> direct;
            for (const auto& cut : all)
                if (tunf.branch_condition(cut, v, X, tracked, pattern)) direct.insert(cut);
            tdzdd::DdStructure<2> keep = dd, drop = dd;
            BranchFilter<true> kf(G, v, rim, X, tracked, pattern);
            keep.zddSubset(kf);
            keep.zddReduce();
            BranchFilter<false> df(G, v, rim, X, tracked, pattern);
            drop.zddSubset(df);
            drop.zddReduce();
            const auto kept = enumerate_sets(keep, num_edges);
            const auto dropped = enumerate_sets(drop, num_edges);
            const std::set<std::vector<char>> kset(kept.begin(), kept.end());
            bool ok = (kset == direct) && (kept.size() + dropped.size() == all.size());
            for (const auto& cut : dropped)
                if (direct.count(cut)) ok = false;
            if (!ok) ++mismatches;
            if (!direct.empty()) ++nonempty;
        }
        std::cout << "{\"selftest\": \"branch filter\", \"forests\": " << all.size() << ", \"filters\": "
                  << selftest_branch << ", \"filters_with_forests\": " << nonempty << ", \"mismatches\": "
                  << mismatches << "}\n";
        return mismatches == 0 ? 0 : 1;
    }
    if (!dump_path.empty()) {
        std::ofstream df(dump_path);
        for (const auto& cut : enumerate_sets(dd, num_edges)) {
            bool first = true;
            df << "{\"cut_edges\": [";
            for (int e = 0; e < num_edges; ++e)
                if (cut[e]) { df << (first ? "" : ", ") << e; first = false; }
            df << "]}\n";
        }
    }

    if (samples_count > 0 && dd.zddCardinality() != "0") {
        std::ofstream sf(samples_path);
        std::mt19937_64 srng(seed ^ 0xabcdef12345ULL);
        Counts sk = count_nodes(dd);
        for (long i = 0; i < samples_count; ++i) {
            std::vector<char> cut = draw(dd, sk, num_edges, srng);
            bool first = true;
            sf << "{\"cut_edges\": [";
            for (int e = 0; e < num_edges; ++e)
                if (cut[e]) { sf << (first ? "" : ", ") << e; first = false; }
            sf << "]}\n";
        }
    }

    std::mt19937_64 rng(seed);
    Unfolder unf(m, cap, num_edges);
    std::string stop = "rounds";
    long round = 0;
    long long added = 0, drawn = 0, ambiguous_total = 0;
    long long validated = 0, validation_failures = 0, validation_ambiguous = 0;
    std::mt19937_64 vrng(seed ^ 0x9e3779b97f4a7c15ULL);
    std::map<int, long long> shortest_hist;
    while (round < rounds) {
        if (remaining == "0") { stop = "none-left"; break; }
        ++round;
        Counts k = count_nodes(dd);
        std::vector<EdgeSet> fresh;
        bool found_nonoverlapping = false;
        for (int s = 0; s < batch; ++s) {
            std::vector<char> cut = draw(dd, k, num_edges, rng);
            ++drawn;
            SampleResult r = unf.examine(cut, per_sample);
            ambiguous_total += r.ambiguous_pairs;
            if (r.paths.empty()) {
                std::ofstream no(out_dir + "/nonoverlapping.json");
                no << "{\"squeeze_log2\": " << -K << ", \"prec_bits\": " << prec << ", \"ambiguous_pairs\": "
                   << r.ambiguous_pairs << ", \"cut_edges\": [";
                bool first = true;
                for (int e = 0; e < num_edges; ++e)
                    if (cut[e]) { no << (first ? "" : ", ") << e; first = false; }
                no << "]}\n";
                found_nonoverlapping = true;
                stop = r.ambiguous_pairs ? "undecided-forest" : "nonoverlapping-forest";
                break;
            }
            ++shortest_hist[r.shortest];
            for (const Found& fd : r.paths) {
                const EdgeSet& line = use_clauses ? fd.clause : fd.glued;
                if (known.count(line)) continue;
                known.insert(line);
                fresh.push_back(line);
                paths_out << unf.record(fd, K) << "\n";
                sets_out << edge_set_json(line) << "\n";
                int vyes = -1, vamb = 0;
                if (use_clauses && validated < validate_first) {
                    vyes = unf.validate(fd.clause, fd.faces.front(), fd.faces.back(), validate_count, vrng, &vamb);
                    ++validated;
                    if (vyes != validate_count) ++validation_failures;
                    validation_ambiguous += vamb;
                }
                clauses_out << "{\"pair\": [" << fd.faces.front() << ", " << fd.faces.back() << "], \"kind\": \""
                            << fd.kind << "\", \"shared\": " << fd.shared << ", \"path_faces\": " << fd.faces.size()
                            << ", \"path_glued\": " << fd.glued.size() << ", \"clause_edges\": " << fd.clause.size()
                            << ", \"subtree_sizes\": [";
                for (size_t i = 0; i < fd.subtree_sizes.size(); ++i)
                    clauses_out << (i ? ", " : "") << fd.subtree_sizes[i];
                const std::string vtext =
                    vyes < 0 ? std::string("null")
                             : "\"" + std::to_string(vyes) + "/" + std::to_string(validate_count) + "\"";
                clauses_out << "], \"validated\": " << vtext << ", \"edges\": [";
                for (size_t i = 0; i < line.size(); ++i) clauses_out << (i ? ", " : "") << line[i];
                clauses_out << "]}\n";
            }
        }
        paths_out.flush();
        sets_out.flush();
        clauses_out.flush();
        if (found_nonoverlapping) break;
        apply_filters(dd, fresh, num_edges);
        added += (long long)fresh.size();
        remaining = dd.zddCardinality();
        int maxlen = 0;
        for (const EdgeSet& e : fresh) maxlen = std::max(maxlen, (int)e.size() + 1);
        log_out << "{\"round\": " << round << ", \"drawn\": " << drawn << ", \"new_paths\": " << fresh.size()
                << ", \"paths_added\": " << added << ", \"longest_new_path_faces\": " << maxlen
                << ", \"remaining\": \"" << remaining << "\", \"zdd_nodes\": " << dd.size()
                << ", \"ambiguous_pairs_total\": " << ambiguous_total << ", \"seconds\": " << secs()
                << ", \"peak_rss_mb\": " << peak_rss_mb() << "}\n";
        log_out.flush();
        if (round % 10 == 0 || remaining == "0")
            std::cerr << "round " << round << ": +" << fresh.size() << " paths (" << added << "), remaining "
                      << remaining << ", ZDD " << dd.size() << " nodes, " << secs() << " s, " << peak_rss_mb()
                      << " MB\n";
    }
    if (remaining == "0") stop = "none-left";

    std::ofstream sum(out_dir + "/summary.json");
    sum << "{\n  \"squeeze_log2\": " << -K << ",\n  \"prec_bits\": " << prec << ",\n  \"seed\": " << seed
        << ",\n  \"batch\": " << batch << ",\n  \"per_sample\": " << per_sample << ",\n  \"rounds\": " << round
        << ",\n  \"forests_drawn\": " << drawn << ",\n  \"initial_lines\": " << initial.size()
        << ",\n  \"paths_added\": " << added << ",\n  \"remaining\": \"" << remaining << "\",\n  \"stop\": \"" << stop
        << "\",\n  \"ambiguous_pairs_total\": " << ambiguous_total << ",\n  \"recheck_failures\": "
        << unf.recheck_failures_ << ",\n  \"zdd_nodes\": " << dd.size() << ",\n  \"seconds\": " << secs()
        << ",\n  \"peak_rss_mb\": " << peak_rss_mb()
        << ",\n  \"lines\": \"" << (use_clauses ? "enclosed-subtree clauses" : "paths") << "\""
        << ",\n  \"branch_validate_base\": " << (validate_base ? "true" : "false")
        << ",\n  \"branch_filters_applied\": " << branch_applied << ",\n  \"branch_filters_checked\": " << branch_checked
        << ",\n  \"branch_check_forests\": " << branch_forests << ",\n  \"branch_check_overlap_failures\": " << branch_fail_overlap
        << ",\n  \"branch_check_condition_failures\": " << branch_fail_condition << ",\n  \"branch_check_ambiguous\": " << branch_ambiguous
        << ",\n  \"shortest_path_faces_histogram\": {";
    bool first = true;
    for (auto& [len, c] : shortest_hist) { sum << (first ? "" : ", ") << "\"" << len << "\": " << c; first = false; }
    sum << "}\n}\n";
    std::cerr << "stop: " << stop << "; remaining " << remaining << "\n";
    return 0;
}
