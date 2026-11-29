// ============================================================================
// branch_filter.hpp: a ZDD filter on rooted forests by how subtrees hang from one vertex.
//
// For a vertex v, a set X of edges at v, and tracked vertices u_1, ..., u_k with a pattern
// p_1, ..., p_k in {0, 1}, the condition is
//   (v's path to the rim leaves v through an edge NOT in X)              [parent side is X-bar]
//   and, for every i, u_i hangs from v through an edge in X (u_i is in W) exactly when p_i = 1.
// W is the union of the subtrees hanging from v through edges in X. BranchFilter<false> removes
// the trees satisfying the condition, BranchFilter<true> keeps only those.
//
// The condition is evaluated on the set of selected edges as a graph: components are followed
// through all selected edges, including the rim edges 0-1 and 0-2 of a rooted forest. A set for
// which v's component meets rim vertices along two different branches is not a rooted forest;
// the condition is false for it (so BranchFilter<false> keeps it and BranchFilter<true> drops it).
//
// The spec follows the selected (cut) edges with its own frontier components, like SpanningTree
// of CountingNonoverlappingUnfoldings (same FrontierManager). Per frontier vertex it keeps the
// component label, and, inside v's component, the class (X or X-bar) of the branch of v the
// vertex lies in. Per component (stored on all its frontier vertices) it keeps whether it holds
// a rim vertex and which tracked vertices, or, for v's component, the class of the branch that
// holds the rim and of the branches that hold the tracked vertices.
// ============================================================================
#pragma once

#include <cstdint>
#include <cstring>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

#include <FrontierManager.hpp>
#include <tdzdd/DdSpec.hpp>
#include <tdzdd/util/Graph.hpp>

struct BranchState {
    int16_t comp;    // component label (a vertex number), 0 = empty slot
    uint8_t cls;     // 0 = not in v's component (or v itself), 1 = branch via X, 2 = via X-bar
    uint8_t pad[5];
    uint64_t info;   // bit 0: rim; bit 1: v; bits 2..17: tracked i (non-v components);
                     // bits 18-19: class of the rim branch, bits 20+2i: class of tracked i (v's component)
};

template<bool KEEP>
class BranchFilter : public tdzdd::PodArrayDdSpec<BranchFilter<KEEP>, BranchState, 2> {
    const tdzdd::Graph& G;
    const FrontierManager fm;
    const int e;
    int vnum;
    std::vector<char> is_rim, in_X;
    std::vector<int> tracked;  // vertex number -> tracked index or -1
    std::vector<char> want;    // want[i]: tracked i must be in W (1) or must not (0)
    int k;

    static constexpr uint64_t INVALID = 1ull << 62;
    static uint64_t rim_class(uint64_t info) { return (info >> 18) & 3u; }
    static uint64_t u_class(uint64_t info, int i) { return (info >> (20 + 2 * i)) & 3u; }

public:
    // v, rim and tracked are vertex names as in the .grh file; X holds edge indices.
    // pattern[i] = 1: tracked i must hang from v through X; 0: it must not. An empty pattern
    // means "all 0 except the last" (the heavy-vertex case k).
    BranchFilter(const tdzdd::Graph& G, int v, const std::vector<int>& rim, const std::vector<int>& X,
                 const std::vector<int>& tracked_names, const std::vector<int>& pattern = {})
        : G(G), fm(G), e(G.edgeSize()) {
        const int nv = G.vertexSize();
        is_rim.assign(nv + 1, 0);
        tracked.assign(nv + 1, -1);
        in_X.assign(e, 0);
        vnum = G.getVertex(std::to_string(v));
        for (int r : rim) is_rim[G.getVertex(std::to_string(r))] = 1;
        for (int x : X) in_X.at(x) = 1;
        k = (int)tracked_names.size();
        if (k < 1 || k > 16) throw std::runtime_error("1 to 16 tracked vertices");
        for (int i = 0; i < k; ++i) tracked[G.getVertex(std::to_string(tracked_names[i]))] = i;
        want.assign(k, 0);
        if (pattern.empty()) want[k - 1] = 1;
        else if ((int)pattern.size() != k) throw std::runtime_error("pattern and tracked differ in length");
        else for (int i = 0; i < k; ++i) want[i] = pattern[i] ? 1 : 0;
        this->setArraySize(fm.getMaxFrontierSize());
    }

    int getRoot(BranchState* s) const {
        std::memset(s, 0, sizeof(BranchState) * fm.getMaxFrontierSize());
        return e;
    }

    int getChild(BranchState* s, int level, int value) const {
        const int idx = e - level;
        const tdzdd::Graph::EdgeInfo& ed = G.edgeInfo(idx);
        for (int x : fm.getEnteringVs(idx)) {
            BranchState& b = s[fm.vertexToPos(x)];
            b.comp = (int16_t)x;
            b.cls = 0;
            std::memset(b.pad, 0, sizeof b.pad);
            b.info = (is_rim[x] ? 1ull : 0ull) | (x == vnum ? 2ull : 0ull) |
                     (tracked[x] >= 0 ? (4ull << tracked[x]) : 0ull);
        }
        const std::vector<int>& fr = fm.getFrontierVs(idx);
        if (value == 1) {
            BranchState& bp = s[fm.vertexToPos(ed.v1)];
            BranchState& bq = s[fm.vertexToPos(ed.v2)];
            const int16_t cp = bp.comp, cq = bq.comp;
            if (cp == cq) return 0;  // cycle
            const bool vp = bp.info & 2ull, vq = bq.info & 2ull;
            uint64_t info;
            const int16_t nc = std::max(cp, cq);
            if (!vp && !vq) {
                info = bp.info | bq.info;
                for (int x : fr) {
                    BranchState& b = s[fm.vertexToPos(x)];
                    if (b.comp == cp || b.comp == cq) { b.comp = nc; b.info = info; }
                }
            } else {
                // the end in v's component and the joining component
                const int vend = vp ? ed.v1 : ed.v2;
                const BranchState& bv = vp ? bp : bq;
                const BranchState& bo = vp ? bq : bp;
                const int16_t cv = bv.comp, co = bo.comp;
                const uint8_t c = (vend == vnum) ? (in_X[idx] ? 1 : 2) : bv.cls;
                info = bv.info;
                const uint64_t oi = bo.info;
                if (oi & 1ull) {
                    // A second component with a rim vertex joins v's component. This cannot happen
                    // in a rooted forest (the rim vertices are one component once the rim edges
                    // are processed), so the set is marked and the condition is reported as
                    // false for it: the filter never claims the clause for such a set, whatever
                    // the edge order and whether v is interior or not.
                    if (rim_class(info)) info |= INVALID;
                    else info |= (uint64_t)c << 18;
                }
                for (int i = 0; i < k; ++i)
                    if (oi & (4ull << i)) info |= (uint64_t)c << (20 + 2 * i);
                for (int x : fr) {
                    BranchState& b = s[fm.vertexToPos(x)];
                    if (b.comp == co) { b.cls = c; b.comp = nc; b.info = info; }
                    else if (b.comp == cv) { b.comp = nc; b.info = info; }
                }
            }
        }
        if (level == 1) {
            const uint64_t info = s[fm.vertexToPos(ed.v1)].info;
            bool cond = (info & 2ull) && !(info & INVALID) && rim_class(info) == 2;
            for (int i = 0; i < k && cond; ++i)
                if ((u_class(info, i) == 1) != (want[i] == 1)) cond = false;
            return (cond == KEEP) ? -1 : 0;
        }
        for (int x : fm.getLeavingVs(idx)) {
            std::memset(&s[fm.vertexToPos(x)], 0, sizeof(BranchState));
        }
        return level - 1;
    }
};
