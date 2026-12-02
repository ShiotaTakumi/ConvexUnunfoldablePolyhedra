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

## The 132-vertex solid (added in version 0.3.0)

- Taken on 2026-12-02 from the working tree of the private repository `DurerProblem` (on top of
  commit `aa45520`; directory `contrib/TonanKamata/vertex_reduction/closed132/` and the files it
  reads from neighbouring directories), into `vertex132/`. The directory `closed132/` was not yet
  committed there. Its files as taken (SHA-256, before the changes listed below):

  | File in `closed132/` | SHA-256 |
  |---|---|
  | `construct.py` | `06bf4d7e2b24e56ca718599610b37bc4d9f5fc8216622486a412f17582a46b9f` |
  | `design.py` | `010947400f887f87e90d1aaefe6615ced5f1c7cdadfa342f514c8ec8fb804f36` |
  | `strong.py` | `463c2b42f0176c05ff37738b0d747a5c2799685129e8ad30c62453f38a8340fd` |
  | `verify.py` | `5bcf3d7915874d0dfddb634ae9f20e3595c422a08dab949d238a65af70cde870` |
  | `weak.py` | `268a1205b4260cfab584348d3bee2142ab6276039667cda2186223b76d5493c6` |
  | `construction.json` | `df5886fa09625f40e6af2737f6ba3df57b56ffd02e0849ddd7867dc7447b6f07` |
  | `solid.json.gz` | `6a6fae77f28451f2e20eb44ac4c3d667636fe99390bd8d250a6dab9a451e078f` |

- `verify.py`, `construction.json` and `solid.json.gz` were taken unchanged. The two templates, their
  clauses and the cover are those of `vertex141/`: `strong_cap/`, `weak_cap/` and the helper files
  `vectors.py`, `geometry.py`, `design_tools.py`, `chart.py` and `trees.py` are copies of the files
  in `vertex141/` (only the first line of `vectors.py` differs). The helper functions that
  `construct.py` imported from `closed141/` were copied into it; in `design.py`, `strong.py` and
  `weak.py` the imports and paths were changed to match, the check of the cover was moved into
  `strong.py`, and the command line argument naming the data directory was renamed to `folder`, as
  for `vertex141/`. No number, coordinate or check was changed: `verify.py` gives the same output as
  in the private repository, and `design.py` reproduces `construction.json`.
- `docs/vertex132.md` was written for this repository from the Japanese notes of the private
  repository.

## The 118-vertex solid (added in version 0.4.0)

- Taken on 2026-12-02 from the working tree of the private repository `DurerProblem` (on top of
  commit `4aa20d8`; directory `contrib/TonanKamata/vertex_reduction/closed118/` and the files it
  reads from neighbouring directories), into `vertex118/`. The directory `closed118/` was not yet
  committed there. Its files as taken (SHA-256, before the changes listed below):

  | File in `closed118/` | SHA-256 |
  |---|---|
  | `construct.py` | `2fda3998d6e9a2d5e4c8fa0296b99c84903dd5be7fe77f5195cd8bcb97338f7b` |
  | `design.py` | `dcacc43309718c505f3ccb71a88349e320a33fdfea4a6b1a0bea28e3b1a7b0dc` |
  | `strong.py` | `68beac2fb388c3a01c937630b383f490638e5390c9bab3c061af857d5168045b` |
  | `verify.py` | `6d17254a15f99dab2affc5d1e75784771547c6db386b9c6327a5419fff754963` |
  | `weak.py` | `9594da60bcb61a7e27853f9b5bd1a0702f00c71d0295754633950b6b44f1c05f` |
  | `construction.json` | `4fb20d3afc8ec0ca811e07d0e48f94fb175c104e58a26c00f6b36e47168e2901` |
  | `solid.json.gz` | `84838ff63d38fdb70be994a6732a46179085f34745acbc12cb72316101fa5561` |

- `verify.py`, `construction.json` and `solid.json.gz` were taken unchanged. The two templates, their
  clauses and the cover are those of `vertex132/`: `strong_cap/`, `weak_cap/` and the helper files
  `vectors.py`, `geometry.py`, `design_tools.py`, `chart.py` and `trees.py` are copies of the files
  in `vertex132/` (only the first line of `vectors.py` differs). The helper functions that
  `construct.py` imported from `closed141/` were copied into it; in `design.py`, `strong.py` and
  `weak.py` the imports and paths were changed to match, the check of the cover was moved into
  `strong.py`, and the command line argument naming the data directory was renamed to `folder`, as
  for `vertex132/`. No number, coordinate or check was changed: `verify.py` gives the same output as
  in the private repository, and `design.py` reproduces `construction.json`.
- `docs/vertex118.md` was written for this repository from the Japanese notes of the private
  repository.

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
