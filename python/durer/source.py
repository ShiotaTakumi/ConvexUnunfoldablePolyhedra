"""Read the template data from the original files in incoming/ (read only).

Two independent readers are provided:
  * read_lean():   FlatDurer/Coordinates.lean (templateTable, templateBirth, templateFaces)
  * read_readme(): the "Coordinates" tables of README.md
Both return the same structure so that the two sources can be compared exactly.
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SOURCE_DIR = REPO / "incoming" / "barish-02aa6aa"
LEAN_FILE = SOURCE_DIR / "FlatDurer" / "Coordinates.lean"
README_FILE = SOURCE_DIR / "README.md"

# Commit of https://github.com/RBarish-UTokyo/Durer-Counterexample-Lean4 the files come from.
SOURCE_COMMIT = "02aa6aaba14b1159a0e1bb9f40023bb4fba7ea71"

# Template row (X, Y, H) is the point (X / 2^XY_BITS, Y / 2^XY_BITS) with height H / 2^H_BITS.
XY_BITS = 168
H_BITS = 296
# The cap below face ABD of the solid carries the template scaled by 2^-RELIEF_BITS in height.
RELIEF_BITS = 16

_TRIPLE_HEX = re.compile(r"\(\s*(0x[0-9a-fA-F]+)\s*,\s*(0x[0-9a-fA-F]+)\s*,\s*(0x[0-9a-fA-F]+)\s*\)")
_TRIPLE_INT = re.compile(r"\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)")


def _lean_block(text, name):
    """Return the text between '[' and the matching ']' of 'def <name> ... := ['."""
    m = re.search(r"def\s+" + re.escape(name) + r"\b[^\n]*:=\s*\[", text)
    if m is None:
        raise ValueError(f"definition {name} not found")
    start = m.end()
    end = text.index("\n]", start)
    return text[start:end]


def read_lean(path=LEAN_FILE):
    text = Path(path).read_text(encoding="utf-8")

    rows = []
    names = []
    for line in _lean_block(text, "templateTable").splitlines():
        m = _TRIPLE_HEX.search(line)
        if m is None:
            continue
        rows.append(tuple(int(g, 16) for g in m.groups()))
        # Comment: "-- <row>  <name>, in triangle a b c" or "-- <row>  X = (0, 0)"
        c = re.search(r"--\s*(\d+)\s+(.*)$", line)
        if c is None or int(c.group(1)) != len(rows) - 1:
            raise ValueError(f"unexpected row comment: {line!r}")
        names.append(c.group(2).split(",")[0].strip())

    birth = [tuple(int(g) for g in m.groups())
             for m in _TRIPLE_INT.finditer(_lean_block(text, "templateBirth"))]
    faces = [tuple(int(g) for g in m.groups())
             for m in _TRIPLE_INT.finditer(_lean_block(text, "templateFaces"))]
    return {"rows": rows, "names": names, "birth": birth, "faces": faces}


def _readme_code_block(text, summary_prefix):
    i = text.index("<summary>" + summary_prefix)
    a = text.index("```", i) + 3
    b = text.index("```", a)
    return text[a:b]


def read_readme(path=README_FILE):
    text = Path(path).read_text(encoding="utf-8")

    rows = []
    birth = []
    row_re = re.compile(r"^(\d+)\s+(.*?)\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s+(0x[0-9a-fA-F]+)\s*$")
    for line in _readme_code_block(text, "Template: 71 vertices").splitlines():
        m = row_re.match(line.strip())
        if m is None:
            continue
        if int(m.group(1)) != len(rows):
            raise ValueError(f"unexpected row number: {line!r}")
        rows.append(tuple(int(m.group(k), 16) for k in (3, 4, 5)))
        tri = re.search(r"(\d+)\s+(\d+)\s+(\d+)$", m.group(2))
        if tri is not None:
            birth.append(tuple(int(g) for g in tri.groups()))
        elif not m.group(2).rstrip().endswith("-"):
            raise ValueError(f"no triangle in row: {line!r}")

    faces = [tuple(int(g) for g in m.groups())
             for m in _TRIPLE_INT.finditer(_readme_code_block(text, "Template: 137 faces"))]
    return {"rows": rows, "birth": birth, "faces": faces}


_TRIPLE_SHEX = re.compile(r"\(\s*(-?0x[0-9a-fA-F]+)\s*,\s*(-?0x[0-9a-fA-F]+)\s*,\s*(-?0x[0-9a-fA-F]+)\s*\)")


def read_solid(path=LEAN_FILE):
    """The solid of Coordinates.lean: solidTable rows (X, Y, Z) (the point (X, Y) / 2^168 with
    height Z / 2^312; Z may be negative) and solidFaces (counterclockwise seen from outside)."""
    text = Path(path).read_text(encoding="utf-8")
    rows = [tuple(int(g, 16) for g in m.groups())
            for m in _TRIPLE_SHEX.finditer(_lean_block(text, "solidTable"))]
    faces = [tuple(int(g) for g in m.groups())
             for m in _TRIPLE_INT.finditer(_lean_block(text, "solidFaces"))]
    return {"rows": rows, "faces": faces}
