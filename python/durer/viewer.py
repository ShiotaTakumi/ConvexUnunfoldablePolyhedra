"""A page to turn the solid of four caps around, and to magnify the plan of one cap exactly.

Usage (from the root of the repository):
  PYTHONPATH=python python3 -m durer.viewer --template-json output/small/unit/cap/template.json \
        --out output/small/unit/stl/solid.html [--fragment FILE]

The page (one HTML file, no library; it opens from the disk) has three views:

  the solid, redrawn   the drawing of durer.stl (solid_schematic.stl): the same stacked triangulation
                       with every vertex at the centroid of its triangle. Not the solid itself.
  the solid, real      the exact coordinates of the solid before any squeeze, rounded to doubles
                       (solid.stl). Its details are far too small to be seen.
  the plan of a cap    the real cap seen from above. The coordinates are kept as integers (units of
                       2^-168, JavaScript BigInt), so the picture is exact at every magnification.

The faces are coloured as Mathematica colours a flat face under its default lights
(python/durer/mma_colors.txt: 25 x 25 colours over the screen components of the normal). The file
in the repository was made earlier by the authors with Mathematica, by the method of
tools/small/mma_colors.wls; that script has not been run in this repository. The text and the
legend of the page are written for the cap of durer.unit (names r, s, F, S_*, and the detectors).

--fragment writes the same page without the document skeleton (for publishing it where the
skeleton is added by the host).
"""

import argparse
import json
import math
from fractions import Fraction as Fr
from pathlib import Path

from . import stl
from .cells import M_LIFT, N_PLANE
from .template import load_json

HERE = Path(__file__).parent


def page_data(t):
    faces = stl.solid_faces(t)
    cell = [k // len(t.faces) for k in range(len(faces))]

    def model(P):
        F = stl.outward(P, faces)
        return {"P": [[float(x) for x in p] for p in P], "faces": [list(f) for f in F],
                "normals": [stl.unit_normal(P, f) for f in F], "cell": cell}

    B = stl.schematic_cap(t)
    lam = Fr(1)
    while True:
        Q = stl.schematic_solid(t, B, lam)
        try:
            stl.outward(Q, faces)
            break
        except ValueError:
            lam /= 2
    dmin = min(math.hypot(t.rows[i][0] - t.rows[j][0], t.rows[i][1] - t.rows[j][1])
               for i in range(t.n) for j in range(i))
    hmax = max(Fr(r[2], N_PLANE * M_LIFT) for r in t.rows[3:])
    edges = {tuple(sorted((f[i], f[(i + 1) % 3]))) for f in faces for i in range(3)}
    xy_bits = N_PLANE.bit_length() - 1
    return {
        "V": 4 * (t.n - 3) + 4, "E": len(edges), "F": len(faces),
        "names": list(t.names),
        "cap": {"bits": xy_bits, "X": [hex(r[0]) for r in t.rows], "Y": [hex(r[1]) for r in t.rows],
                "faces": [list(f) for f in t.faces]},
        "corners": [{"name": "A", "row": 0}, {"name": "B", "row": 1}, {"name": "D", "row": 2}, {"name": "C", "row": t.n}],
        "models": {"schematic": model(Q), "real": model(stl.exact_solid(t))},
        "minDistLog2": round(math.log2(dmin) - xy_bits, 1),
        "capHeightLog2": round(math.log2(hmax.numerator) - math.log2(hmax.denominator)),
        "colors": (HERE / "mma_colors.txt").read_text().strip(),
    }


def build(t):
    """(head, body) of the page."""
    head, body = (HERE / "viewer_template.html").read_text(encoding="utf-8").split("<!--BODY-->")
    data = page_data(t)
    fill = {"{{V}}": str(data["V"]), "{{INNER}}": str(t.n - 3)}
    for k, v in fill.items():
        head, body = head.replace(k, v), body.replace(k, v)
    body = body.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    return head.strip() + "\n", body.strip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template-json", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fragment", default=None)
    args = ap.parse_args(argv)
    t = load_json(args.template_json)
    head, body = build(t)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        + head + "</head>\n<body>\n" + body + "</body>\n</html>\n", encoding="utf-8")
    if args.fragment:
        Path(args.fragment).parent.mkdir(parents=True, exist_ok=True)
        Path(args.fragment).write_text(head + body, encoding="utf-8")
    print(f"{args.out}: {Path(args.out).stat().st_size} bytes")


if __name__ == "__main__":
    main()
