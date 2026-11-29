# incoming: original files received from others

The files here are originals as fetched. They are not edited.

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
