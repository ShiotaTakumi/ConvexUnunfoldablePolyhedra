# Provenance

The contents of this repository were prepared in a private working repository of the authors and
copied here for publication.

## Source

- Private repository `DurerProblem`, commit `e83a1cfb3805fafa87bdbb9b822a5e3b586f699f`
  (2026-11-29 17:13 +0900). The commit dates of a private repository cannot be checked from
  outside; the public record starts with the first commit of this repository and its releases.
- Files that were not yet committed there and were taken from its working tree on 2026-11-29
  (SHA-256 of the files as taken, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `python/durer/stl.py` | `0cdad52f34d9cb1847967aaf1426fc23f7734588aef995d49f9469740c582ac9` |
  | `python/durer/viewer.py` | `36b33cf441f87c5a86b2c81e4522f82c03b5d1ef457e76ce15fc818c8894e3d1` |
  | `python/durer/viewer_template.html` | `bac108d6fb0ba877ad0eb68675aea61706604136ae8bf4fca8c4b08ec4eee9d0` |
  | `python/durer/mma_colors.txt` | `b6558518cc8d6f94ba5fde15e12d33a8694b22cd2a46911b2d2eaae1b9b95c5f` |
  | `tools/small/mma_colors.wls` | `c5bd015ee3dfcd63fc313cce535e9f60841105d3f5686adc23d8a83724a9bef2` |

## What was left out

- Notes of one of the authors on Barish's Lean formalization, and an experiment with Lean. They are
  not part of what is claimed here, and the results here do not depend on them.
- Internal working documents (instructions for collaborators and tools, a request for review).
- Barish's `README.md` (see [incoming/README.md](incoming/README.md)).
- A section of the notes on the small cap that speculated about how the template may have been
  designed.
- Large outputs that the commands of this repository regenerate: every `log.jsonl`,
  `branch_log.jsonl` and `*.log`, and `output/template/split_K128_d16.jsonl`.

## What was changed

- All documents were translated from Japanese into English (`README.md` was written anew). The
  Japanese originals are the authors' working notes; where a translation and the code disagree, the
  code and the files under `output/` are what was run.
- The ZDD code of CountingNonoverlappingUnfoldings is fetched into `third_party/` by `make deps`
  at a fixed commit, instead of being read from a directory of the authors' machine
  (`Makefile`, `cpp/survivor_loop/Makefile`, `python/durer/zdd.py`).
- `python -m durer.check_template` no longer requires Barish's `README.md`; without it, the
  comparison of its tables with `Coordinates.lean` is skipped and reported as skipped.
- The texts of the viewer page (`python/durer/viewer_template.html`) were put into English, and
  the `unit` target of the `Makefile` also writes the STL files and the viewer page.
- `output/template/checks.txt`, `output/small/unit/stl/` and the other files that the checks
  write were regenerated here (see "What was run here" in [README.md](README.md)).
