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

## The 141-vertex solid (added in version 0.2.0)

- Taken on 2026-12-02 from the working tree of the private repository `DurerProblem` (on top of
  commit `81b095b`; directory `contrib/TonanKamata/vertex_reduction/closed141/` and the files it
  reads from neighbouring directories), into `vertex141/`. The directory `closed141/` was not yet
  committed there. Its files as taken (SHA-256, before the changes listed below):

  | File in `closed141/` | SHA-256 |
  |---|---|
  | `construct.py` | `fd8e5ce861f652c8bf9d184bd7cd1725503f35b4d4dc9ee55a48ccbe1c63984b` |
  | `design.py` | `97d91445bdde37534e1581f0b097772c90f231965ee52d5109a54705f3d05e90` |
  | `strong.py` | `0ccdee5ce893e1ce8f621d6fa69a08f4f9eae5195f1dd8d93f7003c600fda3bb` |
  | `verify.py` | `7e47beefdd32566a864d13911cd4289c90e52e074d3ff23c956b9c3f7c2d1e97` |
  | `weak.py` | `5e15fc3d5a15ce6dfd120f79eef09275d7f5bce7c830420b366158b5730a2981` |
  | `construction.json` | `9b3830ca1b8a6e3b0657235cc39975c7b6242c70e6b00cc24ee59bf2f39899a6` |
  | `solid.json.gz` | `596aeb3906df14c59d8466199f8b545503c9e9ce719c9bec0a92dae46ac7a618` |
  | `viewer.html` | `09982e6534c95463b376f685ad85c28f5e13671af05fd41573b77f7f65f96a36` |

- Files were gathered into one directory: the cap with 40 interior vertices and the files of its
  cover went to `vertex141/strong_cap/`, and the cap with 8 interior vertices and its checking
  code went to `vertex141/weak_cap/` (`cap.json`, `develop.py` and `tree_cover.py` were renamed
  from the names used during the search). Helper functions that the scripts imported from other
  directories were copied into `vectors.py`, `geometry.py`, `design_tools.py`, `chart.py` and
  `trees.py`; the check of the cover, which was a separate script, was moved into `strong.py`.
  The paths inside the scripts were changed to match, and the command line argument naming the
  data directory of `strong.py` and `weak.py` was renamed to `folder`. No number, coordinate or
  check was changed: `verify.py` gives the same output as in the private repository, and
  `design.py` reproduces `construction.json`.
- The texts of `vertex141/viewer.html` were put into English.
- `docs/vertex141.md` was written for this repository from the Japanese notes of the private
  repository.
- Left out: the notes and intermediate solids of the search for smaller solids.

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
