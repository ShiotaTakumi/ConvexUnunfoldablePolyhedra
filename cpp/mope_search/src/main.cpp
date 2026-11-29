// ============================================================================
// mope_search: enumerate the minimal overlapping path unfoldings of the cap.
//
// A path f0, f1, ..., fk of faces (consecutive ones sharing an edge, all distinct) is unfolded
// into the plane by keeping each shared edge glued. It is recorded when fk overlaps f0 (their
// interiors intersect) and no other pair fi, fj with j >= i + 2 overlaps. Paths are extended
// face by face from every base face f0 (depth-first), and a branch stops as soon as the new face
// overlaps an earlier face:
//   * overlaps f0 (and nothing else): record, stop;
//   * overlaps some fi, i >= 1: stop without recording (the shorter path fi..fk is found from
//     base fi, and every tree containing this path contains that one).
// Every overlapping unfolding of the whole cap contains a recorded path (the tree path between
// the closest overlapping pair), so removing the trees that contain a recorded path removes
// exactly the overlapping ones. A pair whose test is too close to call at the working precision
// is counted as "ambiguous", written to the ambiguous file, and treated as not overlapping (the
// branch continues). Only paths with f0 < fk are written (each path is found from both ends).
//
// Usage:
//   mope_search --mesh data/template/mesh.txt --squeeze-log2 K --prec P
//               [--out paths.jsonl] [--ambiguous ambiguous.jsonl]
//               [--bases all|f,f,...] [--max-nodes N] [--max-len L]
//   mope_search --mesh ... --squeeze-log2 K --prec P --check-fans
// The squeeze is s = 2^-K. The summary is printed as JSON on stdout.
// ============================================================================
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

#include "unfold.hpp"

namespace {

struct Stats {
    std::map<int, long long> nodes, recorded, pruned;
    long long ambiguous_pairs = 0;
    long long ambiguous_paths = 0;
    long long written = 0;
    long long total_nodes = 0;
    bool aborted = false;
};

class Search {
public:
    Search(const Cap& cap, long long max_nodes, int max_len, std::ostream* out, std::ostream* amb,
           long squeeze_log2)
        : cap_(cap), max_nodes_(max_nodes), max_len_(max_len), out_(out), amb_(amb), K_(squeeze_log2) {
        in_path_.assign(cap.F.size(), false);
    }

    void run_base(int f0) {
        run_base_setup(f0);
        dfs();
        in_path_[f0] = false;
    }

    // Knuth's estimator of the size of the search tree below base f0: walk down choosing a random
    // continuing child, and add (product of the numbers of continuing children above) times the
    // numbers of children / recorded children at each level. Unbiased for the totals of the
    // full depth-first search with the same stopping rules.
    struct Estimate {
        double nodes = 0, recorded = 0, max_depth = 0;
        std::map<int, double> nodes_by_length, recorded_by_length;
    };

    Estimate probe(int f0, unsigned long long& rng) {
        Estimate est;
        run_base_setup(f0);
        double W = 1.0;
        while ((int)path_.size() < max_len_) {
            const int len = (int)path_.size();
            int cont[3], nc = 0, nchild = 0, nrec = 0;
            for (int k = 0; k < 3; ++k) {
                const Transition& t = cap_.F[path_.back().face].tr[k];
                if (t.g < 0 || in_path_[t.g]) continue;
                ++nchild;
                int st = evaluate_child(k);
                if (st == 1) ++nrec;
                if (st == 0) cont[nc++] = k;
            }
            est.nodes += W * nchild;
            est.recorded += W * nrec;
            est.nodes_by_length[len + 1] += W * nchild;
            if (nrec) est.recorded_by_length[len + 1] += W * nrec;
            if (nc == 0) break;
            rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17;
            const int k = cont[rng % (unsigned long long)nc];
            W *= nc;
            Placed g;
            place_next(path_.back(), k, g);
            in_path_[g.face] = true;
            path_.push_back(std::move(g));
        }
        est.max_depth = (double)path_.size();
        for (const Placed& p : path_) in_path_[p.face] = false;
        path_.clear();
        return est;
    }

    Stats stats;

private:
    void run_base_setup(int f0) {
        Placed b;
        place_base(cap_, f0, b);
        path_.clear();
        path_.push_back(std::move(b));
        in_path_[f0] = true;
    }

    // Place the child across slot k of the last face, classify it, and remove it again.
    // Returns 2 = pruned (overlaps an inner face), 1 = recorded (overlaps f0), 0 = continues.
    int evaluate_child(int k) {
        Placed g;
        place_next(path_.back(), k, g);
        const int L = (int)path_.size() + 1;
        int status = 0;
        for (int i = 1; i + 2 < L && status == 0; ++i)
            if (overlap(path_[i], g, nullptr) == Verdict::Yes) status = 2;
        if (status == 0 && L >= 3 && overlap(path_[0], g, nullptr) == Verdict::Yes) status = 1;
        return status;
    }

    const Cap& cap_;
    long long max_nodes_;
    int max_len_;
    std::ostream* out_;
    std::ostream* amb_;
    long K_;
    std::vector<Placed> path_;
    std::vector<bool> in_path_;

    void place_next(const Placed& f, int k, Placed& g) { ::place_next(cap_, f, k, g); }

    void write_path(std::ostream& os, const char* kind, double depth_log2, int with_face) {
        os << "{\"schema_version\": 1, \"record_type\": \"partial_unfolding\", "
           << "\"base_pair\": {\"base_face\": " << path_[0].face << ", \"base_edge\": " << path_[1].edge_in << "}, "
           << "\"symmetric_used\": false, \"faces\": [";
        for (size_t i = 0; i < path_.size(); ++i) {
            const Placed& p = path_[i];
            double cx = (p.x[0] + p.x[1] + p.x[2]) / 3.0, cy = (p.y[0] + p.y[1] + p.y[2]) / 3.0;
            double ang = std::atan2(p.alpha.im.d(), p.alpha.re.d()) * 180.0 / M_PI;
            int e = i == 0 ? path_[1].edge_in : p.edge_in;
            char buf[256];
            std::snprintf(buf, sizeof buf, "{\"face_id\": %d, \"gon\": 3, \"edge_id\": %d, \"x\": %.17g, \"y\": %.17g, \"angle_deg\": %.17g}",
                          p.face, e, cx, cy, ang);
            os << (i ? ", " : "") << buf;
        }
        os << "], \"overlap\": {\"kind\": \"" << kind << "\", \"with_face_index\": " << with_face;
        if (std::isfinite(depth_log2)) os << ", \"depth_log2\": " << depth_log2;
        os << "}, \"numeric\": {\"prec_bits\": " << g_prec << ", \"squeeze_log2\": " << -K_ << "}}\n";
    }

    void dfs() {
        if (stats.aborted) return;
        const int len = (int)path_.size();
        if (len >= max_len_) return;
        for (int k = 0; k < 3; ++k) {
            const Placed& cur = path_.back();
            const Transition& t = cap_.F[cur.face].tr[k];
            if (t.g < 0 || in_path_[t.g]) continue;
            Placed g;
            place_next(cur, k, g);
            path_.push_back(std::move(g));
            in_path_[t.g] = true;
            const int L = len + 1;  // number of faces in the path
            ++stats.nodes[L];
            if (++stats.total_nodes > max_nodes_) stats.aborted = true;

            // Compare the new face with f1 .. f_{L-3}, then with f0.
            const Placed& nf = path_.back();
            bool pruned = false, recorded = false, ambiguous = false;
            for (int i = 1; i + 2 < L && !pruned; ++i) {
                Verdict v = overlap(path_[i], nf, nullptr);
                if (v == Verdict::Yes) pruned = true;
                else if (v == Verdict::Ambiguous) ambiguous = true;
            }
            double depth = NAN;
            if (!pruned && L >= 3) {
                Verdict v = overlap(path_[0], nf, &depth);
                if (v == Verdict::Yes) recorded = true;
                else if (v == Verdict::Ambiguous) ambiguous = true;
            }
            if (ambiguous) {
                ++stats.ambiguous_pairs;
                if (amb_) write_path(*amb_, "ambiguous", NAN, -1);
            }
            if (pruned) {
                ++stats.pruned[L];
            } else if (recorded) {
                ++stats.recorded[L];
                if (path_[0].face < nf.face) {
                    ++stats.written;
                    if (out_) write_path(*out_, "face-face", depth, 0);
                }
            } else if (!stats.aborted) {
                dfs();
            }
            in_path_[t.g] = false;
            path_.pop_back();
            if (stats.aborted) return;
        }
    }
};

// Develop the fan of faces around every interior vertex and compare the turning angle with the
// angle defect 2*pi - (sum of the face angles at the vertex), computed independently.
double log2_abs(const R& x) {
    if (x.is_zero()) return -INFINITY;
    long e;
    double m = mpfr_get_d_2exp(&e, x.v, MPFR_RNDN);
    return std::log2(std::fabs(m)) + (double)e;
}

std::string json_num(double x) {
    if (!std::isfinite(x)) return "null";
    std::ostringstream os;
    os.precision(10);
    os << x;
    return os.str();
}

// x as a decimal string with `digits` significant digits.
std::string dec_string(const R& x, int digits) {
    char buf[512];
    mpfr_snprintf(buf, sizeof buf, "%.*Re", digits, x.v);
    return buf;
}

int check_fans(const Mesh& m, const Cap& cap) {
    const int n = (int)m.X.size();
    double worst_rel_log2 = -INFINITY;
    double min_defect_log2 = INFINITY, max_defect_log2 = -INFINITY;
    int nonpositive = 0;
    std::cout << "{\n  \"check\": \"fans\",\n  \"vertices\": [\n";
    bool first = true;
    for (int w = 3; w < n; ++w) {
        // faces around w in counterclockwise order: from face f containing w at slot i, the next
        // face across the edge (w, next) is the neighbor at the slot where w is the first vertex.
        int f0 = -1;
        for (int f = 0; f < (int)m.faces.size() && f0 < 0; ++f)
            for (int j = 0; j < 3; ++j)
                if (m.faces[f].v[j] == w) f0 = f;
        R angle_sum(0);
        int f = f0, steps = 0;
        C alpha(R(1), R(0));
        do {
            const MeshFace& mf = m.faces[f];
            int j = 0;
            while (mf.v[j] != w) ++j;
            // angle at w
            const V3& P = cap.P[w];
            V3 a = cap.P[mf.v[(j + 1) % 3]] - P;
            V3 b = cap.P[mf.v[(j + 2) % 3]] - P;
            angle_sum = angle_sum + atan2(sqrt(dot(cross(a, b), cross(a, b))), dot(a, b));
            // slot j is the edge w -> v[j+1]; going across the edge v[j+2] -> w (slot j+2)
            // turns counterclockwise around w.
            const Transition& t = cap.F[f].tr[(j + 2) % 3];
            alpha = alpha * t.c;
            f = t.g;
            ++steps;
        } while (f != f0 && steps < 1000);
        R defect = mul2(pi(), 1) - angle_sum;
        R turn = atan2(alpha.im, alpha.re);  // the developed frame of f0 after one turn
        // After a full turn the frame of f0 is rotated by -defect (the fan closes up short).
        R diff = abs(turn + defect);
        const double dlog = log2_abs(defect);
        const double diff_log2 = log2_abs(diff);
        if (defect.sgn() <= 0) ++nonpositive;
        if (diff_log2 - dlog > worst_rel_log2) worst_rel_log2 = diff_log2 - dlog;
        if (dlog < min_defect_log2) min_defect_log2 = dlog;
        if (dlog > max_defect_log2) max_defect_log2 = dlog;
        std::cout << (first ? "" : ",\n") << "    {\"vertex\": " << w << ", \"degree\": " << steps
                  << ", \"defect_sign\": " << defect.sgn() << ", \"defect_log2\": " << dlog
                  << ", \"turn_plus_defect_log2\": " << json_num(diff_log2) << ", \"defect\": \"" << dec_string(defect, 120)
                  << "\"}";
        first = false;
    }
    std::cout << "\n  ],\n  \"nonpositive_defects\": " << nonpositive
              << ",\n  \"min_defect_log2\": " << min_defect_log2 << ",\n  \"max_defect_log2\": " << max_defect_log2
              << ",\n  \"worst_relative_mismatch_log2\": " << json_num(worst_rel_log2) << "\n}\n";
    // Pass: every defect positive (convex), and the developed turn agrees with the defect to at
    // least half of the relative precision available for the smallest defect (absolute errors are
    // about 2^-P, so a defect of size 2^-m is known to about 2^-(P - m) relative).
    return (nonpositive == 0 && worst_rel_log2 < -0.5 * ((double)g_prec + min_defect_log2)) ? 0 : 1;
}

}  // namespace

int main(int argc, char** argv) {
    std::string mesh_path, out_path, amb_path, bases = "all";
    long K = 0;
    long long max_nodes = 1LL << 62;
    int max_len = 1 << 20;
    bool fans = false;
    long probes = 0;
    unsigned long long seed = 88172645463325252ULL;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        auto val = [&]() -> std::string {
            if (i + 1 >= argc) { std::cerr << "missing value for " << a << "\n"; std::exit(2); }
            return argv[++i];
        };
        if (a == "--mesh") mesh_path = val();
        else if (a == "--squeeze-log2") K = std::stol(val());
        else if (a == "--prec") g_prec = std::stol(val());
        else if (a == "--out") out_path = val();
        else if (a == "--ambiguous") amb_path = val();
        else if (a == "--bases") bases = val();
        else if (a == "--max-nodes") max_nodes = std::stoll(val());
        else if (a == "--max-len") max_len = std::stoi(val());
        else if (a == "--check-fans") fans = true;
        else if (a == "--probes") probes = std::stol(val());
        else if (a == "--seed") seed = std::stoull(val());
        else { std::cerr << "unknown argument " << a << "\n"; return 2; }
    }
    if (mesh_path.empty() || g_prec <= 0 || K < 0) {
        std::cerr << "usage: mope_search --mesh mesh.txt --squeeze-log2 K --prec P [options]\n";
        return 2;
    }
    // Coordinates must be read exactly: X has up to 169 bits, H up to 301 bits.
    if (g_prec < 640) { std::cerr << "precision must be at least 640 bits\n"; return 2; }
    set_precision(g_prec);

    Mesh m = read_mesh(mesh_path);
    auto t0 = std::chrono::steady_clock::now();
    Cap cap = build_cap(m, K);
    if (fans) return check_fans(m, cap);

    std::vector<int> base_list;
    if (bases == "all") {
        for (int f = 0; f < (int)m.faces.size(); ++f) base_list.push_back(f);
    } else {
        std::stringstream ss(bases);
        std::string tok;
        while (std::getline(ss, tok, ',')) base_list.push_back(std::stoi(tok));
    }

    if (probes > 0) {
        Search search(cap, max_nodes, max_len, nullptr, nullptr, K);
        double tot_nodes = 0, tot_rec = 0;
        std::map<int, double> nbl, rbl;
        std::cout << "{\n  \"prec_bits\": " << g_prec << ",\n  \"squeeze_log2\": " << -K
                  << ",\n  \"probes_per_base\": " << probes << ",\n  \"per_base\": [\n";
        bool first = true;
        for (int f0 : base_list) {
            double bn = 0, br = 0, dmax = 0;
            for (long p = 0; p < probes; ++p) {
                auto e = search.probe(f0, seed);
                bn += e.nodes; br += e.recorded;
                if (e.max_depth > dmax) dmax = e.max_depth;
                for (auto& kv : e.nodes_by_length) nbl[kv.first] += kv.second / probes;
                for (auto& kv : e.recorded_by_length) rbl[kv.first] += kv.second / probes;
            }
            bn /= probes; br /= probes;
            tot_nodes += bn; tot_rec += br;
            std::cout << (first ? "" : ",\n") << "    {\"base\": " << f0 << ", \"nodes_est\": " << bn
                      << ", \"recorded_est\": " << br << ", \"max_depth_seen\": " << dmax << "}";
            first = false;
        }
        double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        auto dump = [](const std::map<int, double>& mp) {
            std::ostringstream os;
            os << "{";
            bool f = true;
            for (auto& [k, v] : mp) { os << (f ? "" : ", ") << "\"" << k << "\": " << v; f = false; }
            os << "}";
            return os.str();
        };
        std::cout << "\n  ],\n  \"nodes_est_total\": " << tot_nodes << ",\n  \"recorded_est_total\": " << tot_rec
                  << ",\n  \"seconds\": " << secs << ",\n  \"nodes_est_by_length\": " << dump(nbl)
                  << ",\n  \"recorded_est_by_length\": " << dump(rbl) << "\n}\n";
        return 0;
    }

    std::ofstream out, amb;
    if (!out_path.empty()) out.open(out_path);
    if (!amb_path.empty()) amb.open(amb_path);
    Search search(cap, max_nodes, max_len, out_path.empty() ? nullptr : &out, amb_path.empty() ? nullptr : &amb, K);
    std::vector<long long> per_base_nodes;
    for (int f0 : base_list) {
        long long before = search.stats.total_nodes;
        search.run_base(f0);
        per_base_nodes.push_back(search.stats.total_nodes - before);
        if (search.stats.aborted) break;
    }
    double secs = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

    const Stats& st = search.stats;
    auto dump = [](const std::map<int, long long>& mp) {
        std::ostringstream os;
        os << "{";
        bool first = true;
        for (auto& [k, v] : mp) { os << (first ? "" : ", ") << "\"" << k << "\": " << v; first = false; }
        os << "}";
        return os.str();
    };
    std::cout << "{\n"
              << "  \"prec_bits\": " << g_prec << ",\n"
              << "  \"squeeze_log2\": " << -K << ",\n"
              << "  \"bases\": " << base_list.size() << ",\n"
              << "  \"bases_done\": " << per_base_nodes.size() << ",\n"
              << "  \"complete\": " << (st.aborted || max_len < (1 << 20) ? "false" : "true") << ",\n"
              << "  \"aborted_by_max_nodes\": " << (st.aborted ? "true" : "false") << ",\n"
              << "  \"max_len\": " << max_len << ",\n"
              << "  \"total_nodes\": " << st.total_nodes << ",\n"
              << "  \"recorded_paths_both_directions\": " << [&] { long long s = 0; for (auto& kv : st.recorded) s += kv.second; return s; }() << ",\n"
              << "  \"written_paths\": " << st.written << ",\n"
              << "  \"ambiguous_tests\": " << st.ambiguous_pairs << ",\n"
              << "  \"seconds\": " << secs << ",\n"
              << "  \"nodes_by_length\": " << dump(st.nodes) << ",\n"
              << "  \"recorded_by_length\": " << dump(st.recorded) << ",\n"
              << "  \"pruned_by_length\": " << dump(st.pruned) << ",\n"
              << "  \"nodes_per_base\": [";
    for (size_t i = 0; i < per_base_nodes.size(); ++i) std::cout << (i ? ", " : "") << per_base_nodes[i];
    std::cout << "]\n}\n";
    return 0;
}
