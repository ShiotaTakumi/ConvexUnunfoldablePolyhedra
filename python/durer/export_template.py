"""Write the template data used by the search and counting tools.

Usage:  PYTHONPATH=python python3 -m durer.export_template

Outputs (data/template/, generated, do not edit by hand):
  template.json     vertices (exact hex numerators), faces, edges with ids, face neighbors
  mesh.txt          the same mesh in a plain text form read by the C++ search tool
  polyhedron.grh    the graph for TdZdd: line i is edge i as "u v" (template row numbers)
  forced_rim.jsonl  two one-edge "MOPE" lines {"edges": [e]} for the rim edges 0-1 and 0-2

Counting spanning trees of the template graph G that contain the rim edges 0-1 and 0-2 is the
same as counting spanning trees of G with the rim contracted to one point (the third rim edge
becomes a loop and never appears). Those are the cut forests rooted on the rim, one rim vertex per
component. The counting binary removes every tree in which none of the edges of a line is cut, so a
line with the single edge e forces e to be cut. This avoids the parallel edges that contracting the
rim would create.
"""

import argparse
import json
from pathlib import Path

from . import source
from .template import load

OUT_DIR = source.REPO / "data" / "template"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)
    export(load("lean"), args.out_dir)


def export(t, out_dir, extra=None):
    """Write template.json, mesh.txt, polyhedron.grh and forced_rim.jsonl for the template t."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    data = {
        "schema_version": 1,
        "source": {
            "repository": "https://github.com/RBarish-UTokyo/Durer-Counterexample-Lean4",
            "commit": source.SOURCE_COMMIT,
            "file": "FlatDurer/Coordinates.lean",
        },
        "scale": {
            "plane": f"x = X / 2^{source.XY_BITS}",
            "height": f"h = H / 2^{source.H_BITS}",
            "cap": f"(x, y, -s * h / 2^{source.RELIEF_BITS}) at vertical squeeze s",
        },
        "rim": [0, 1, 2],
        "birth": [list(b) for b in t.birth] if t.birth is not None else None,
        "vertices": [
            {"id": v, "name": t.names[v], "X": hex(X), "Y": hex(Y), "H": hex(H)}
            for v, (X, Y, H) in enumerate(t.rows)
        ],
        "faces": [
            {"face_id": f, "vertices": list(tri),
             "neighbors": [{"edge_id": e, "face_id": g} for e, g in t.face_neighbors[f]]}
            for f, tri in enumerate(t.faces)
        ],
        "edges": [
            {"edge_id": e, "vertices": list(uv), "faces": t.edge_faces[e], "rim": e in t.rim_edges}
            for e, uv in enumerate(t.edges)
        ],
    }
    if extra:
        data.update(extra)
    (out_dir / "template.json").write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")

    # Plain text mesh for C++.
    lines = [f"# template mesh, source commit {source.SOURCE_COMMIT}",
             f"# plane x = X / 2^{source.XY_BITS}, height h = H / 2^{source.H_BITS}, cap z = -s h / 2^{source.RELIEF_BITS}",
             f"vertices {t.n}"]
    lines += [f"{v} {X:x} {Y:x} {H:x}" for v, (X, Y, H) in enumerate(t.rows)]
    lines.append(f"faces {len(t.faces)}")
    for f, (a, b, c) in enumerate(t.faces):
        nb = " ".join(f"{e} {-1 if g is None else g}" for e, g in t.face_neighbors[f])
        lines.append(f"{f} {a} {b} {c} {nb}")
    lines.append(f"edges {len(t.edges)}")
    lines += [f"{e} {u} {v}" for e, (u, v) in enumerate(t.edges)]
    (out_dir / "mesh.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    (out_dir / "polyhedron.grh").write_text("".join(f"{u} {v}\n" for u, v in t.edges), encoding="utf-8")

    e01, e12, e02 = t.rim_edges
    (out_dir / "forced_rim.jsonl").write_text(
        json.dumps({"edges": [e01]}) + "\n" + json.dumps({"edges": [e02]}) + "\n", encoding="utf-8")

    try:
        shown = out_dir.resolve().relative_to(source.REPO)
    except ValueError:
        shown = out_dir
    print(f"wrote {shown}/: template.json, mesh.txt, polyhedron.grh, forced_rim.jsonl")
    print(f"rim edge ids: 0-1 -> {e01}, 1-2 -> {e12}, 0-2 -> {e02}")


if __name__ == "__main__":
    main()
