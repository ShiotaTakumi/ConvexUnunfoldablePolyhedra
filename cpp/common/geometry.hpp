// ============================================================================
// geometry.hpp: the cap mesh, the local frame of every face, and the maps that
// unfold a face onto its neighbor.
//
// Input (data/template/mesh.txt, written by durer.export_template):
//   vertices N, then "id X Y H" (hex numerators), faces F, then
//   "f a b c  e0 g0  e1 g1  e2 g2" (counterclockwise; slot k is the edge a->b, b->c, c->a,
//   g = -1 on the rim), edges E, then "e u v".
//
// The cap at vertical squeeze s = 2^-K is the surface (x, y, z) with
//   x = X / 2^168, y = Y / 2^168, z = -H / 2^(312 + K).
//
// Every face f gets an orthonormal frame (origin at its first vertex a, e1 along b - a, e2 in
// the face, counterclockwise seen from above) and local complex coordinates of its vertices.
// For neighbors f, g sharing the edge u-v, the map g-local -> f-local is z -> c z + d. It is
// computed from the exact 3D difference v - u (never from propagated positions), so short
// edges (down to 2^-115) do not amplify rounding errors.
// ============================================================================
#pragma once

#include <fstream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

#include "mp.hpp"

struct MeshFace {
    int v[3];
    int edge[3];
    int nbr[3];
};

struct Mesh {
    std::vector<std::string> X, Y, H;  // hex numerators
    std::vector<MeshFace> faces;
    std::vector<std::pair<int, int>> edges;
};

inline Mesh read_mesh(const std::string& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("cannot open " + path);
    Mesh m;
    std::string line, word;
    int n = -1;
    auto next_data_line = [&](std::string& out) {
        while (std::getline(in, out)) {
            if (!out.empty() && out[0] != '#') return true;
        }
        return false;
    };
    next_data_line(line);
    {
        std::istringstream ss(line);
        ss >> word >> n;
        if (word != "vertices") throw std::runtime_error("expected 'vertices'");
    }
    for (int i = 0; i < n; ++i) {
        next_data_line(line);
        std::istringstream ss(line);
        int id;
        std::string x, y, h;
        ss >> id >> x >> y >> h;
        if (id != i) throw std::runtime_error("vertex ids out of order");
        m.X.push_back(x);
        m.Y.push_back(y);
        m.H.push_back(h);
    }
    next_data_line(line);
    {
        std::istringstream ss(line);
        ss >> word >> n;
        if (word != "faces") throw std::runtime_error("expected 'faces'");
    }
    for (int i = 0; i < n; ++i) {
        next_data_line(line);
        std::istringstream ss(line);
        int id;
        MeshFace f;
        ss >> id >> f.v[0] >> f.v[1] >> f.v[2];
        for (int k = 0; k < 3; ++k) ss >> f.edge[k] >> f.nbr[k];
        if (id != i) throw std::runtime_error("face ids out of order");
        m.faces.push_back(f);
    }
    next_data_line(line);
    {
        std::istringstream ss(line);
        ss >> word >> n;
        if (word != "edges") throw std::runtime_error("expected 'edges'");
    }
    for (int i = 0; i < n; ++i) {
        next_data_line(line);
        std::istringstream ss(line);
        int id, u, v;
        ss >> id >> u >> v;
        m.edges.push_back({u, v});
    }
    return m;
}

struct Transition {
    int g = -1;      // neighbor face (-1 on the rim)
    int edge = -1;   // edge id
    C c, d;          // g-local -> f-local: z -> c z + d
    int gu, gv, gw;  // indices in g of the shared vertices u, v (f's slot k, k+1) and of the third
};

struct FaceFrame {
    V3 e1, e2;
    C z[3];  // local coordinates of the face's vertices
    Transition tr[3];
};

struct Cap {
    std::vector<V3> P;
    std::vector<FaceFrame> F;
    const Mesh* mesh;

    C project(int f, const V3& d) const { return C(dot(d, F[f].e1), dot(d, F[f].e2)); }
};

inline Cap build_cap(const Mesh& m, long squeeze_log2) {
    Cap cap;
    cap.mesh = &m;
    const int n = (int)m.X.size();
    cap.P.resize(n);
    for (int i = 0; i < n; ++i) {
        cap.P[i].x = R::from_hex(m.X[i], -168);
        cap.P[i].y = R::from_hex(m.Y[i], -168);
        cap.P[i].z = R::from_hex(m.H[i], -(312 + squeeze_log2), true);
    }
    const int nf = (int)m.faces.size();
    cap.F.resize(nf);
    for (int f = 0; f < nf; ++f) {
        const MeshFace& mf = m.faces[f];
        const V3& a = cap.P[mf.v[0]];
        V3 d1 = cap.P[mf.v[1]] - a;
        V3 d2 = cap.P[mf.v[2]] - a;
        V3 nrm = cross(d1, d2);
        if (nrm.z.sgn() <= 0) throw std::runtime_error("face normal does not point up");
        R L1 = sqrt(dot(d1, d1));
        R Ln = sqrt(dot(nrm, nrm));
        FaceFrame& fr = cap.F[f];
        fr.e1 = scale(d1, R(1) / L1);
        fr.e2 = scale(cross(nrm, d1), R(1) / (Ln * L1));
        fr.z[0] = C(R(0), R(0));
        fr.z[1] = C(L1, R(0));
        fr.z[2] = cap.project(f, d2);
    }
    for (int f = 0; f < nf; ++f) {
        const MeshFace& mf = m.faces[f];
        for (int k = 0; k < 3; ++k) {
            Transition& t = cap.F[f].tr[k];
            t.g = mf.nbr[k];
            t.edge = mf.edge[k];
            if (t.g < 0) continue;
            const int u = mf.v[k], v = mf.v[(k + 1) % 3];
            const MeshFace& mg = m.faces[t.g];
            t.gu = t.gv = t.gw = -1;
            for (int j = 0; j < 3; ++j) {
                if (mg.v[j] == u) t.gu = j;
                else if (mg.v[j] == v) t.gv = j;
                else t.gw = j;
            }
            if (t.gu < 0 || t.gv < 0 || t.gw < 0) throw std::runtime_error("neighbor does not share the edge");
            V3 duv = cap.P[v] - cap.P[u];
            R L2 = dot(duv, duv);
            C df = cap.project(f, duv);
            C dg = cap.project(t.g, duv);
            C c = df * conj(dg);
            t.c = C(c.re / L2, c.im / L2);
            t.d = cap.F[f].z[k] - t.c * cap.F[t.g].z[t.gu];
        }
    }
    return cap;
}
