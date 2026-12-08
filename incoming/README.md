# incoming: files taken from others

The files of `barish-02aa6aa/` are originals as fetched. The files of `demaine-a5c5464/` are
tables copied by hand from originals (see there). None of them is edited.

## barish-02aa6aa/

- Source: <https://github.com/RBarish-UTokyo/Durer-Counterexample-Lean4> (Robert D. Barish, published 2026-11-27)
- Commit: `02aa6aaba14b1159a0e1bb9f40023bb4fba7ea71`
- Licence: Apache License 2.0 (`barish-02aa6aa/LICENSE`, the licence file of that repository)
- Fetched: 2026-11-28, from raw.githubusercontent.com. The git blob hashes were compared with the tree of the commit.

| File | Bytes | git blob | Here |
|---|---|---|---|
| `FlatDurer/Coordinates.lean` | 88,140 | `0be4dbbd609d7fc0fa92af8638d1edc3229fe903` | included, unchanged |
| `LICENSE` | 11,357 | `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64` | included, unchanged |
| `README.md` | 98,643 | `7d74e2d55b50743a74a4220ba210da9b774256cc` | not included |

What is used from `Coordinates.lean` is data only: the coordinates of the template (`templateTable`),
the triangles of the stacking (`templateBirth`), the table of faces (`templateFaces`), and the
placement of the template in the four cells of the solid (`solidTable`, `solidFaces`, `cellRow`,
`cellIndex`). The file is read as text by `python/durer/source.py`; Lean is not run.

In the private working repository the "Coordinates" tables of Barish's `README.md` were also
compared with `Coordinates.lean`, and agreed. That README is not redistributed here, so this
comparison is not run in this repository (`python -m durer.check_template` says so).

The STL models of that repository (`models/`) are not to scale and were not taken.

Files derived from these coordinates are listed in [NOTICE](../NOTICE).

## demaine-a5c5464/

- Source: <https://github.com/edemaine/ununfoldable-convex> (Erik D. Demaine)
- Commit: `a5c5464dcdaa908c6030629a8cee6452c900f7f4` (branch `main`)
- Licence: no licence file was found in the root of that repository when it was read
  (2026-12-08). The tables below are not covered by the licence of this repository; see
  [NOTICE](../NOTICE).
- Taken: 2026-12-08. **These are excerpts, not the original files.** The tables that are needed
  were typed by hand from the pages of the original files shown in a browser
  (raw.githubusercontent.com); nothing was downloaded. For the first three files, the SHA-256 of
  the typed values, written with `json.dumps(..., separators=(',', ':'))`, was compared with the
  value computed in the browser by `JSON.stringify` on the same part of the original, and agreed.
  Each file here is that string followed by one newline.
- The programs of that repository were not run. Its Lean files were not read.

| File | Original | Contents | Characters | SHA-256 (the string without the newline) |
|---|---|---|---:|---|
| `cap_28v_3rim_stacked.tables.json` | `examples/champions/cap_28v_3rim_stacked.json` | `P` (plan), `Z` (heights), `faces` | 9,933 | `39161490a90e71fd4b3dbf0d54a24478f093dd64da28351be42832bb996820a1` |
| `cap_28v_3rim_zerodeg3.tables.json` | `examples/champions/cap_28v_3rim_zerodeg3.json` | `P_exact`, `Z_exact`, `faces` | 8,068 | `2694d987f1f0b0899d7ab9e8c77531da185a3dad3a8a33e0c85833fb78b81c6f` |
| `polyhedron_87v_bot_cap.rows.json` | `examples/champions/polyhedron_87v_170f_zerodeg3_r12_finite_z_certified.json` | the rows `[index, x, y, z]` of the vertices 0 to 11 and 37 of the bottom cap | 764 | `a148e092939aeefba80263d10b7d8884f537710c79cf69c50f87c2643d40994b` |
| `polyhedron_87v_bot_cap.t3_faces.json` | the same file | the 17 faces of the smaller cap (the blocker T3 there) and the guard face `[3, 37, 2]`; an extract made by us, not compared with the original by a hash (the faces are determined by the coordinates, and the convexity check of the 70-vertex solid confirms them) | 172 | `09821c8b721176e508f25dc3493ded6052e4c26711bbf8807dafecf56512a35f` |

What is used: the coordinates and faces of the cap `cap_28v_3rim_stacked`, and the coordinates
and faces of the smaller cap of the 87-vertex solid (its vertices 4 to 11). How they are used is
described in [docs/vertex70.md](../docs/vertex70.md). `vertex70/design.py` compares the SHA-256 of
the first three files with the values above. `cap_28v_3rim_zerodeg3.tables.json` is the
28-vertex cap of that repository without vertices of degree 3; the 70-vertex solid does not use
it ([docs/vertex70.md](../docs/vertex70.md), section 2.6), and `design.py` only checks its hash.

Files derived from these tables are listed in [NOTICE](../NOTICE).
