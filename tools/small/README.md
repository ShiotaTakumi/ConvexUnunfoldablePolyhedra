# tools/small

One-off scripts used in the exploration described in [docs/small.md](../../docs/small.md). They are
not part of the proof draft. Run each from the root of the repository with
`PYTHONPATH=python python3 tools/small/<name>.py`; work files are written to `build/`.

| File | What it does |
|---|---|
| `drop_cases.py`, `case_table.py` | Remove the last vertex of each pocket in turn, and tabulate the forests that appear and the parents that are fixed in them |
| `group_drop.py` | Remove a frame vertex together with all rows stacked on it |
| `design.py` | Build other designs (two with 50 interior vertices) from the parts of `durer.gadget` and test them |
| `frame_test2.py`, `scale_frame.py`, `scale_test.py` | Try other numbers of frame vertices and other exponents |
| `game.py`, `search.py`, `barish_check.py` | A coarse model: the frame as points, a detector as a "guard of an exit" |
| `descend.py`, `descend2.py` | Make the exponents of the parts cap coarser one at a time (or in pairs), checking with `fo_zdd` each time |
| `certify_descend.py`, `describe.py`, `round_test.py` | Round the resulting cap and check it; print it as a table; try rounding to fewer bits |
| `omit_search.py` | Leave out one detector, vary the exponents and the place of V at random, and see whether the property survives |
| `frame_roles.py` | In the frame game (`durer.frame`), extract the forests that only one detector of the template kills (`output/small/frame_roles.json`) |
| `frame_omit.py` | Write the designs with one detector of the template's frame left out, for hill climbing with `fo_frame search` |
| `frame_random.py` | Make random frames and detectors, for hill climbing with `fo_frame search` |
| `lab.py`, `opener_test.py` | Enumerate small real caps exhaustively and look only at the parents of the frame vertices; check how a vertex leaves through a detector |
| `unit_descend.py`, `unit_minimal.py` | Make the exponents of the cap with 41 interior vertices (`durer.unit`) coarser one at a time; remove one vertex at a time and see whether a forest without overlap appears |
| `unit_local.py`, `unit_removal.py` | With a vertex removed, search exhaustively and exactly around a known forest; collect the forests found in `output/small/unit/removal.json` and check them again exactly (`make unit-removal`) |
| `hub_only.py` | In the frame game, try at random designs with detectors on a single vertex (forests are left every time) |
| `mma_colors.wls` | Make the table of face colours under Mathematica's default lights (Wolfram Engine), used by the HTML viewer (`python/durer/mma_colors.txt`) |
