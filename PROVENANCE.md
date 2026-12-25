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

## The 101-vertex solid

- Taken on 2026-12-03 from the private repository `DurerProblem` at commit `46867de` (directory
  `contrib/TonanKamata/vertex_reduction/closed101/` and the files it reads from neighbouring
  directories), into `vertex101/`. Its files as taken (SHA-256, before the changes listed below):

  | File in `closed101/` | SHA-256 |
  |---|---|
  | `construct.py` | `9b61138bc80e8a795ea8a5b07bfb71421e0d7057a2f53850a59981f2411c3c7e` |
  | `verify.py` | `17335886084ddd4a6aeec3bde1a0befd2a0dc2fa89321bdb77838ff24dfad1f8` |
  | `recipe.json` | `eaf12e3bff12f96d0d8aa5adc38d5ae68945916e8f811da168f4b3e600f95267` |
  | `short.json` | `c13be3b851f00df20090c1c4ecc7889ed642b6e46ba303c22094e06c6fe84197` |
  | `long.json` | `4f11c7e5680c6d1b432941f05e6bafd549b9441edd17591a48f2f4e2b4bd6b14` |
  | `weak-certificate.json` | `7caf785ed1c211b4fb090ab56858cbbbb2f109a6a2aae99f65bc3cb9fb986b4f` |
  | `solid.json.gz` | `fff3cffeb49e81610ef3e2d104a58d2f07a68435e9b0b2df837db232f1823e67` |
  | `viewer.html` | `20be4c36d550491f3c31f159af298b4727ff064c223d5e0e69c8b9c49a81636d` |

  The scripts of `closed101/` imported their checks from neighbouring directories of the same
  commit; these files were (SHA-256):

  | File | SHA-256 |
  |---|---|
  | `closed102/construct.py` | `e4895dfa147002075cead70806fe5e4710d704ada455f9ee20f6edc768ecd457` |
  | `closed102/verify.py` | `bb7420f4631f33f03cb2bd638fd117aa27c6494b3726e817ef89c88288b844cb` |
  | `closed102/strong.py` | `6a5e19d7448770f0525ff98f94e9c1b3b8d2feaa03d8642b28271843c9cd9a0c` |
  | `closed102/weak.py` | `100257ca0b7967efc86779951053e8e27a31341a055c22b75cb3e002034699ee` |
  | `three124/lens_polar/verify.py` | `1f162b55f8cf9e55d62164eb4d8605eea039a1b6b81985236117d155a794ca19` |

- `recipe.json`, `short.json`, `long.json`, `weak-certificate.json` and `solid.json.gz` were taken
  unchanged. The two strong caps are placed from the same template as those of `vertex118/`, and
  `strong_cap/`, `chart.py` and `weak_cap/develop.py`, `weak_cap/tree_cover.py`,
  `weak_cap/verify_polygons.py` are copies of the files in `vertex118/` (in `verify_polygons.py`,
  whose own command line is not used here, the list of case files must now be given, since
  `vertex101/` has no `weak_cap/cap.json`). Apart from these and the check of the cover in
  `strong.py` (below), no code was copied from `vertex118/`.
- The scripts were gathered into the directory, as for `vertex118/`. `construct.py` contains the
  helper functions it imported from `closed102/construct.py`; it also writes the solid with the
  keys in the saved order and without a final newline, so that its output is byte for byte the
  decompressed `solid.json.gz`. `verify.py` contains the check of the four disks from
  `closed102/verify.py` and the rational hull check from `three124/lens_polar/verify.py`, and
  also checks that `construct.py` rebuilds the saved solid. `strong.py` is `closed102/strong.py`
  with the paths changed to `strong_cap/` and with the check of the cover (from `vertex118/strong.py`)
  moved into it. `weak.py` contains the functions of `closed102/weak.py` that `closed101/verify.py`
  used (`get_cap` and `test_cap`, the latter without its unused search for new paths) and the
  replay of `weak-certificate.json` from `closed101/verify.py`; it can also be run on its own. No
  number, coordinate or check was changed: `verify.py` gives the same results as in the private
  repository (the lines of the two weak caps also show the uncovered count and the smallest
  overlap margin).
- The texts of `vertex101/viewer.html` were put into English.
- Left out: `closed101/README.md` (the Japanese notes).

## The 100-vertex solid (added in version 0.6.0)

- Taken on 2026-12-06 from the private repository `DurerProblem` at commit `938c47d` (directories
  `tools/below101/closed100/` and `output/below101/closed100/`), into `vertex100/`. The files as
  taken (SHA-256, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `output/below101/closed100/recipe.json` | `8b26e515cc902a90def523eb33d0876c00ae791c02922dbbc84cdc1e2da06da3` |
  | `output/below101/closed100/solid.json.gz` | `c58ad8eaaddc756a47cc9ab08c171ff34e7f70a880439223dc0bb3ea86331b06` |
  | `output/below101/closed100/weak-certificate.json` | `285c8656937183da2b86a7ebac5fb7c7b02fd72c63fcc1774207e6c2c4deecff` |
  | `output/below101/closed100/strong-paths.jsonl` | `1ef076a23629c7d57211d601f258c1871b7f68ab014b2c2a504802dadb6b2c39` |
  | `output/below101/closed100/strong-leaves.jsonl` | `167593c87df471b7c6ab83cad5d9dd7f0f02500bb58582dbe5af8a5dfa2837ca` |
  | `tools/below101/closed100/c100.py` | `59aca4d7a5b9e0a0b15598edd185bcfa9f952ca075cdcb245e5c07a5af3d3d01` |
  | `tools/below101/closed100/construct100.py` | `706f6861837d6167309ca074aec707a73fd6a4575c8d531e6a23b6ea26f0f0e2` |
  | `tools/below101/closed100/verify100.py` | `408a2128ecaa1c5ef72099cd8c85731f97944fda65d3a598f553cf9409c59ad1` |
  | `tools/below101/closed100/recheck_weak.py` | `6d5bd910bde48e7cd20d6d34baf47f816958aae1b29c774ffb18120ce509e0b9` |
  | `tools/below101/closed100/weakcap.py` | `11b050942f82a5086104b04896e482bc1292119c68ac052fd6bcc9467dee9619` |

- The five data files were taken unchanged; the two clause lists are stored as
  `vertex100/strong_cap/paths.jsonl` and `vertex100/strong_cap/leaves.jsonl`.
- In the private repository, `verify100.py` read the strong-cap template and the checks of the
  caps from the directories from which `vertex101/` was made. Here the same files are taken from
  `vertex101/`: `strong_cap/cap.json`, `strong_cap/topology.json`, `strong_cap/hinges.py`,
  `chart.py`, `weak_cap/develop.py`, `weak_cap/tree_cover.py` and `weak_cap/verify_polygons.py`
  are copies of the files in `vertex101/`. `strong_cap/check.py` and `strong_cap/coverage.drat.gz`
  of `vertex101/` belong to its own clause list and are not used.
- The scripts were gathered into the directory, as for `vertex101/`. `construct.py` is
  `construct100.py` with the helper functions of `c100.py`; it compares its output with the
  decompressed `solid.json.gz` byte for byte. `verify.py` has the checks of `verify100.py`, with
  the rational hull check and the check of the four disks in the form of `vertex101/verify.py`.
  `strong.py` is `vertex101/strong.py` with the rims and the numbers of clauses of this solid and
  with another check of the cover: the count with the ZDD tool `cpp/survivor_loop`, with the same
  options as in `verify100.py`, where `vertex101/strong.py` replays a DRAT proof (the mesh file
  given to the tool holds the coordinates of the template here and those of cap 0 of the solid
  there; with `--rounds 0` the tool only counts on the graph); it also compares the count of the
  ZDD before any clause is applied with the determinant. `weak.py` has the
  functions `first_tree` and `test_cap` of `vertex101/weak.py` unchanged; it reads the weak caps
  from the solid, as `verify100.py` did, since this solid has no template file of its own for
  them. `recheck_weak.py` was taken with its imports, its heading, its command-line part and the
  wording of its output lines changed. No number, coordinate or check was changed: `verify.py` gives the same results as
  `verify100.py` in the private repository.
- `design.py` was written for this repository. Its functions `turned_plan` and `stack` follow
  `weakcap.py`, which read a variant of the weak-cap template kept in the private repository; the
  first two coordinates of that variant are those of `vertex118/weak_cap/cap.json`, which
  `design.py` reads instead, and its third coordinates are not used. `design.py` rebuilds the
  weak-cap template of `recipe.json` exactly.
- `docs/vertex100.md` was written for this repository from the Japanese notes of the private
  repository and from `docs/vertex101.md`.
- Left out: `design100.py`, which solved the frame with rounded rationals, ran the first-order
  tool `fo_zdd` for the clause lists of the larger caps, and found the paths of the smaller caps
  with the function `test_cap` of `closed102/weak.py` (the one that is in `vertex101/weak.py`);
  `weakcap.py` as such (see `design.py` above); `checks.txt`, the output of `verify100.py` there;
  and the Japanese notes.

## The 100-vertex solid with 120 faces (added in version 0.7.0)

- Taken on 2026-12-08 from the private repository `DurerProblem` at commit `97f3d1c` (directories
  `tools/below101/poly100/` and `output/below101/poly100/`), into `vertex100/faces120/`. The files
  as taken (SHA-256, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `output/below101/poly100/flat.json` | `b6de44ac03774ff69c86720d7e4d48152b5e481964f2215f15bbb4b7c35f97ae` |
  | `output/below101/poly100/solid.json.gz` | `db98fde036c145d3553d29c2dd8ea912dfc63d90bf02ff6b6d449d32dd026b9a` |
  | `output/below101/poly100/strong-paths.jsonl` | `01691421171c498368b68abc521e9d36f0fe79e29756c6aa0f6ec889f1e8fc76` |
  | `output/below101/poly100/strong-leaves.jsonl` | `123bbc822a84c9a81a66de966402303f6a922b1b96fbf1cfe90ddf5a75db4642` |
  | `tools/below101/poly100/poly100.py` | `21ae6c174b26905672eb215462289f190d8b7e8ae8bcee975746444a62233520` |

- The four data files were taken unchanged; the two clause lists are stored as `paths.jsonl` and
  `leaves.jsonl`. The solid it starts from, `output/below101/closed100/solid.json.gz` there, is
  `vertex100/solid.json.gz` here (the same bytes).
- `poly100.py` was divided into three scripts. `flatten.py` has its class `Base` (the linear
  systems, the convexity test of the search, the merging of the triangles); it compares its output
  with the decompressed `solid.json.gz` byte for byte. `verify.py` has its checks. `search.py` has
  its greedy search. The changes:
  - the hull check is the function `supports` of `vertex100/verify.py`, which accepts polygonal
    faces, where `poly100.py` had its own; the check that the polygons are the triangles of the
    100-vertex solid glued along the flat edges, and that only heights changed, is as there;
  - the check of the four caps is the function `check_decomposition` of `vertex100/verify.py`;
  - the check of the strong caps reads the template, the development of paths and the helper
    functions from `vertex100/strong_cap/` and `vertex100/chart.py`, where `poly100.py` read them
    from the directories from which `vertex101/` was made; the function `geometry` with the
    gradient polygons taken over the merged faces is the same;
  - the cover is counted as in `vertex100/strong.py` (the function `check_cover` there, with the
    clause files of this directory), which also compares the count before any clause with the
    determinant;
  - the weak caps are checked by `vertex100/weak.py` and `vertex100/recheck_weak.py`;
  - `search.py` tests the weak caps with the functions of `vertex100/weak.py` and keeps its
    working files under `build/faces120/`.
  No number, coordinate or check was changed: `verify.py` gives the same results as
  `poly100.py verify` in the private repository.
- `search.py`, run here on 2026-12-08, wrote the four data files again with the same bytes.
- The way of making an edge flat by changing the height of one vertex comes from an experiment of
  one of the authors (Kamata) on a solid with three caps, which is not in this repository.
- `docs/vertex100-faces120.md` was written for this repository from the Japanese notes of the
  private repository.
- Left out: `checks.txt`, the output of `poly100.py verify` there, and the Japanese notes.

## The 70-vertex solid (added in version 0.8.0)

- The two cap templates of this solid are due to Erik D. Demaine
  (<https://github.com/edemaine/ununfoldable-convex>, commit
  `a5c5464dcdaa908c6030629a8cee6452c900f7f4`). The tables copied from that repository are in
  `incoming/demaine-a5c5464/`; how they were copied and compared is in
  [incoming/README.md](incoming/README.md), and their status with respect to the licence is in
  [NOTICE](NOTICE). The four files there are the files of the same directory of the private
  repository, unchanged.
- Taken on 2026-12-08 from the private repository `DurerProblem` at commit `02b39b0` (directories
  `tools/below101/closed70/` and `output/below101/closed70/`), into `vertex70/`. The files as
  taken (SHA-256, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `output/below101/closed70/recipe.json` | `e840a92490428647f444a770112f7eaee534ceda21fbec97e77b4ab910dbdb2d` |
  | `output/below101/closed70/solid.json.gz` | `972b4a8800e71fd0ff09d530edc490aacbf5f2ad6d21b5e7d805063a5b15422e` |
  | `output/below101/closed70/cap.json` | `c7929dae993998fa570314ccb03e2404b9b9abc84f44c729a2d120771ef7ee05` |
  | `output/below101/closed70/weak-certificate.json` | `79b3ceda5149205458bd995a8a91eef1040fc88cfe7bffcf79d86715124688e5` |
  | `output/below101/closed70/strong-paths.jsonl` | `4b0f2e4f1eef7217863f8b662bfd98336eb98f144c780caedeff8a663eb55d73` |
  | `output/below101/closed70/strong-leaves.jsonl` | `d1123f1127c1b8cb1cce80a12b8983ade94b587498aeb96de180a02aa15c50e3` |
  | `tools/below101/closed70/c70.py` | `4796c20fa3c7c46d3831a9af6f893ba1f9b3f73e952795a2d94a69270ce199b2` |
  | `tools/below101/closed70/construct70.py` | `a55119249b3aaf6072b1c6ca4dd2f33c5ce07628abf9617c41e1745aa0c2aa0c` |
  | `tools/below101/closed70/design70.py` | `d4a2efe68755c07a43339dcc6d33b5939062b758e27a10713d9ea2d2187a33df` |
  | `tools/below101/closed70/verify70.py` | `c1d3fab938c58993970a89d89dadef2f7dec4d5a0102138f0fa7e78e8ddaa235` |

- `solid.json.gz`, `weak-certificate.json` and the two clause lists were taken unchanged; the
  clause lists are stored as `vertex70/strong_cap/paths.jsonl` and
  `vertex70/strong_cap/leaves.jsonl`.
- `recipe.json` has the entries of the private file unchanged and one more, `weak_names`, the
  names of the vertices of the weak-cap template; in the private repository these names were
  written in `c70.py`.
- `strong_cap/cap.json` has the names, points, faces and edges of the private `cap.json`
  unchanged, without its entry `rim` (the rim is the first three vertices). In the private
  repository the solid was built from the tables of `incoming/demaine-a5c5464/` each time; here
  `construct.py` reads `strong_cap/cap.json`, and `design.py` checks that this file is what the
  tables give. `strong_cap/topology.json` was written here from `cap.json` in the form of
  `vertex100/strong_cap/topology.json`.
- The scripts were gathered into the directory, as for `vertex100/`. `construct.py` is
  `construct70.py` with the helper functions of `c70.py`; it compares its output with the
  decompressed `solid.json.gz` byte for byte. In the private repository `verify70.py` read the
  checks of the caps from the directories from which `vertex100/` was made; here `verify.py`,
  `strong.py`, `weak.py` and `recheck_weak.py` are the files of `vertex100/` with the names of the
  frame, the rims of the caps and the numbers of this solid (28 vertices, 51 faces and 78 edges
  in a strong cap; 125 paths and 319 leaves; 1,685,848,191,816,256 rim-rooted forests; 151 paths
  and 63,800 spanning trees in a weak cap), and `chart.py`, `strong_cap/hinges.py` and the three
  files of `weak_cap/` are copies of the files of `vertex100/`. No number, coordinate or check
  was changed: `verify.py` gives the same results as `verify70.py` in the private repository,
  except that `verify70.py` also compared the SHA-256 of two of the copied tables, which
  `design.py` does here for three.
- `design.py` was written for this repository from the function `make_recipe` of `design70.py`
  and the function `strong_cap` of `c70.py`. It rebuilds `strong_cap/cap.json` and `recipe.json`
  exactly and prints the angles of the frame.
- `docs/vertex70.md` was written for this repository from the Japanese notes of the private
  repository and from `docs/vertex100.md`.
- Left out: the parts of `design70.py` that ran the first-order tool `fo_zdd` for the clause
  lists of the larger caps and found the paths of the smaller caps with the function `test_cap`
  of `vertex101/weak.py` in its learning mode; `explore70.py`, the experiments behind the remarks
  of `docs/vertex70.md`, section 2.6 (SHA-256 of the file there:
  `1a2c72900404d51ccf4e70d8de68c7e5f5929250fd0b64c37c4dc8d5a8368a53`); `checks.txt`, the output
  of `verify70.py` there; and the Japanese notes.

## The 70-vertex solid with 88 faces (added in version 0.8.0)

- Taken on 2026-12-08 from the private repository `DurerProblem` at commit `02b39b0` (directories
  `tools/below101/poly70/` and `output/below101/poly70/`), into `vertex70/faces88/`. The files as
  taken (SHA-256, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `output/below101/poly70/flat.json` | `f146569f86f78c89298b353b151d7276f7cceefae957552bc963056ced38f3f6` |
  | `output/below101/poly70/solid.json.gz` | `49be7923bd9b7581291e0e9ea776fd98e4cc36bd8895d1335bebc569927fa1a5` |
  | `output/below101/poly70/strong-paths.jsonl` | `7d2d29aea3104b42edc7b1b6f256d14d920512dd65efe58fc5834a430a3fcc3d` |
  | `output/below101/poly70/strong-leaves.jsonl` | `09459074f83da648c279b86fce50c47e908e4b225459c74845006802ff0f0098` |
  | `tools/below101/poly70/poly70.py` | `ecc14ec9c0ed9485a619c809b3816ebfc688a434085739a6f42d23110ca30eb7` |

- The four data files were taken unchanged; the two clause lists are stored as `paths.jsonl` and
  `leaves.jsonl`. The solid it starts from, `output/below101/closed70/solid.json.gz` there, is
  `vertex70/solid.json.gz` here (the same bytes). The paths of the weak caps are those of
  `vertex70/weak-certificate.json`; the private directory holds a copy of that file.
- In the private repository `poly70.py` loads `poly100.py`, the script from which
  `vertex100/faces120/` was made, and adds its own search. Here `flatten.py` and `verify.py` are
  the files of `vertex100/faces120/` with the parent directory `vertex70/` and the numbers of this
  solid (88 faces: 48 triangles, 32 quadrilaterals, 8 pentagons; 156 edges; 5,848 strict signs;
  17 flat edges in a strong cap and 7 in a weak cap; 118 paths and 359 leaves). No number,
  coordinate or check was changed: `verify.py` gives the same results as `poly70.py verify` in
  the private repository.
- `search.py` has the search of the command `shuffle` of `poly70.py` (candidates tried in a
  random order given by a seed), in one process and with the seed 1 as its default; it keeps its
  working files under `build/faces88/`. The command `search` of `poly70.py` (candidates in sorted
  order, several processes), which gave 90 faces, was left out, and so was the part that learns
  new paths for a weak cap, which was never used in the run that gave the stored files.
- `search.py`, run here on 2026-12-08, wrote the four data files again with the same bytes.
- `docs/vertex70-faces88.md` was written for this repository from the Japanese notes of the
  private repository and from `docs/vertex100-faces120.md`.
- Left out: `checks.txt`, the output of `poly70.py verify` there, and the Japanese notes.

## The proof for the 70-vertex solid with 88 faces (added in version 1.0.0)

- Taken on 2026-12-09 from the private repository `DurerProblem` at commit `a6f8595`, into
  `vertex70/faces88/whole/`. The files as taken (SHA-256, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `tools/below101/whole/certify88.py` | `150801e7b6062744c4256d39115a36212afeaadcbd5a1b3f77d003c259591fea` |
  | `tools/below101/whole/count88.py` | `35bb152c8ae4f6fac58f431ec0a02aa2372d3d75ebabd25490d87dff5eabd633` |
  | `tools/below101/whole/whole.py` | `cde638ef95ebbcc42b0e5c7eb94e873f87f4aaa881d0aedecc40304bc4e6784c` |
  | `contrib/TonanKamata/convex70/check_convex.py` | `b90100a53c02a247851d0a5b242c34fe43aa74754e08b16a9fa673f3e8dd6e1c` |
  | `contrib/TonanKamata/convex70/README.md` | `6471077ea6a7e978fbeb0b8539516914270b4cdbf035f78cb294f8b600d6b7fa` |
  | `build/whole/p88/paths_L26.jsonl` (not committed there; written by the search on 2026-12-09) | `6881642017fa03f4d89675681b87813fdb35f7fa21fd122dde555ca77c08e52b` |

- `convex.py` is `check_convex.py`, unchanged (by T. Kamata, with an AI assistant). Section 4 of
  `docs/vertex70-faces88-whole.md` is the note `contrib/TonanKamata/convex70/README.md` put into
  English. The viewer page of that directory was left out.
- `paths.jsonl.gz` is `paths_L26.jsonl` packed with `gzip -n -9`; the SHA-256 above is that of
  the unpacked list, which `certify.py` and `count.py` record in their summaries.
- `certify.py` is `certify88.py` and `count.py` is `count88.py`, with these changes: they read
  the solid from `vertex70/faces88/solid.json.gz` (the same bytes as
  `output/below101/poly70/solid.json.gz` there) and the list from `paths.jsonl.gz`; they take
  `mope_enum` from the copy here instead of a directory of the authors' machine, and the two
  numbering functions from `numbering.py` instead of `whole.py`; they no longer take the greatest
  number of faces as an argument; they write a summary of one run, without times, to
  `certify.json` and `count.json`, and end with an error when a path is not certified or a tree
  remains. The functions that load the solid, translate the numbering, look for the witness point
  and test it (`setup`, `candidate`, `certify`, `chunk`, `spanning_trees`) are unchanged except
  for the two names and three comments.
- `numbering.py` has the functions `sub`, `cross`, `dot`, `orient` and `edge_list` of `whole.py`,
  unchanged.
- `mope_enum/` has six files of the repository `UnunfoldablePolyhedra` of T. Shiota, a working
  repository of earlier work on enumerating overlapping partial unfoldings, at commit `be8dbc4`
  (the files were last changed there in commit `8a73128`), unchanged; their comments are in
  Japanese. Their author places them under the licence of this repository. SHA-256:

  | File | SHA-256 |
  |---|---|
  | `mope_enum/__init__.py` | `97a9e37814a4049f31fd81729c5d6976b9b2d09abcff320583d51920de581722` |
  | `mope_enum/field.py` | `f662205e0f4b12383b933eb510260fd1358e976b540b7bec1bc3b05b3a43ae18` |
  | `mope_enum/judge.py` | `1cc22385081dd3e986f60182d8ba37eb7affcd31afd7a0962e4dc04643c7aa5b` |
  | `mope_enum/polyhedron.py` | `0b4674578f5884d5ba9d6fc0ae460f736bc6575b161043790288aba8f656617f` |
  | `mope_enum/recheck.py` | `6a9013d8a885f0c86952d5fe77a9368077cd41db79b2ab435465145a30664ae3` |
  | `mope_enum/unfolding.py` | `94ce7c20f8feb893e9f5e1c0def75d095407c079eedcb5476a39cb8cd36c8cad` |

  `field.py` is there because the other modules load it; its exact arithmetic with square roots
  is not used by `certify.py`. The other files of that package (the enumeration, its drivers and
  tests) were left out.
- `certify.json` and `count.json` were written here on 2026-12-09 by
  `make vertex70-faces88-whole-certify` and `make vertex70-faces88-whole-count`. The numbers
  agree with the summaries of the private repository (`output/below101/whole/certify88.json`,
  `count88.json`), which were made with `spanning_tree_zdd` at commit `5cac995` of
  CountingNonoverlappingUnfoldings; here it is the commit that `make deps` fetches.
- Left out: the search that found the list (`cpp/solid_loop`, `tools/below101/whole/paths88.py`,
  `whole.py` apart from the five functions), its logs, the count of the same list by that search
  program, the record of every path with its witness point (about 14 MB;
  `make vertex70-faces88-whole-certify` writes it to `build/faces88-whole/`), and the Japanese
  notes (`docs/below101.md`, section 13.8, from which `docs/vertex70-faces88-whole.md` was
  written).

## The 62-vertex solid with 78 faces and its proof (added in version 1.1.0)

- Taken on 2026-12-23 from the private repository `DurerProblem` at commit `3acf5f4`, into
  `vertex62/faces78/`. The files as taken (SHA-256, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `output/below101/below70/poly62/q78/solid.json.gz` | `2220e47b8a9683296a003a013768ff27b75d83aa934aa8c6edb5c8609618875c` |
  | `build/below70/settle88/q78/paths_L24.jsonl` (not committed there; written by the search on 2026-12-23) | `64d080e8fc507228b702fa441288d74418e2f5d7eebe260698c459a798daeb93` |
  | `tools/below101/whole/certify88.py` (unchanged since version 1.0.0) | `150801e7b6062744c4256d39115a36212afeaadcbd5a1b3f77d003c259591fea` |
  | `tools/below101/whole/count88.py` (unchanged since version 1.0.0) | `35bb152c8ae4f6fac58f431ec0a02aa2372d3d75ebabd25490d87dff5eabd633` |
  | `tools/below101/below70/settle88.py` (runs the two scripts above on another solid; not taken) | `4f83e05d8e964596d822ed643dbf9bd34acd45d70ced344ca85850da6d219376` |

- `solid.json.gz` has the points, the 120 triangles, the 78 polygons and the 42 flat edges of the
  file above, unchanged, and a list of names for the 62 points (the frame `c`, `r1`, `r2`, `d`;
  `0:` and `1:` for the two larger caps, with the name of the vertex of Demaine's template where
  the vertex comes from one, and `*_W1`, `*_W2` for the vertices that replace a triple; `2:` and
  `3:` for the two smaller caps, `v3` to `v9`). The note and the list of cap names of the
  original file were dropped. It is packed with a fixed time stamp, so its SHA-256
  (`9554a6f828839f8deb58aeef9ac94d66460db81437dfc080a045e3df2bf93af7`) differs from the one above.
- `whole/paths.jsonl.gz` is `paths_L24.jsonl` packed with a fixed time stamp; the SHA-256 above is
  that of the unpacked list, which `certify.py` and `count.py` record in their summaries.
- `whole/certify.py` and `whole/count.py` are the files of `vertex70/faces88/whole/` (version
  1.0.0) with these changes: the first lines of their descriptions; the names of the solid and of
  the work folder; `numbering.py` and `mope_enum/` are taken from `vertex70/faces88/whole/`
  instead of the directory of the script; and in `certify.py` the one line marked `FINER GRID`
  (the witness point is rounded to a grid 512 bits finer;
  `docs/vertex62-faces78-whole.md`, section 6.2). `diff` against the files of
  `vertex70/faces88/whole/` shows exactly this.
- In the private repository the same checks were run by `settle88.py`, which writes copies of
  `certify88.py` and `count88.py` with only the file names replaced. There the interval check
  was made in two passes: `certify88.py` as it is certified 27,739 of the 34,812 paths, and a
  copy with the finer grid certified the other 7,073. Here all 34,812 paths are tested with the
  finer grid in one run.
- `whole/certify.json` and `whole/count.json` were written here on 2026-12-23 by
  `make vertex62-faces78-whole-certify` and `make vertex62-faces78-whole-count`. The numbers
  agree with the summaries of the private repository
  (`output/below101/below70/poly62/q78/certify88.json`, `count88.json`), where the count was
  made with `spanning_tree_zdd` at commit `5cac995` of CountingNonoverlappingUnfoldings; here it
  is the commit that `make deps` fetches.
- `convex.py`, `numbering.py` and `mope_enum/` are not copied again; the ones of
  `vertex70/faces88/whole/` are used.
- Left out: the programs that built the caps and the solid and searched for them
  (`tools/below101/below70/` there), the first-order model used in that search, the search that
  found the list (`cpp/solid_loop`), the other solids made on the way (with 68 and 64 vertices,
  and with 120, 94, 92, 86 and 84 faces), a second list of paths for this solid and a second
  implementation of the check (`tools/below101/independent/` there;
  `docs/vertex62-faces78-whole.md`, section 7), the record of the exchanges with GPT-6.3-Astra,
  and the Japanese notes (`docs/below101.md`, sections 17.14 to 17.16, from which
  `docs/vertex62-faces78-whole.md` was written).

## The 60-vertex solid with 66 faces and its proof (added in version 1.2.0)

- Taken on 2026-12-25 from the private repository `DurerProblem` at commit `da2eb98`, into
  `vertex60/faces66/`. The files as taken (SHA-256, before the changes listed below):

  | File | SHA-256 |
  |---|---|
  | `output/below101/below70/poly60/j66/solid.json.gz` | `de8174b640eae942a8a5a97c6b57b6b8929f7df4050b25222c681a34b59d90d0` |
  | `build/below70/settle88/j66/paths_L20.jsonl` (not committed there; written by the search on 2026-12-24) | `4402feaf8eac9b4db3b6787c7192677682d6309b32e28b891b14c018a865b217` |
  | `tools/below101/whole/certify88.py` (unchanged since version 1.0.0) | `150801e7b6062744c4256d39115a36212afeaadcbd5a1b3f77d003c259591fea` |
  | `tools/below101/whole/count88.py` (unchanged since version 1.0.0) | `35bb152c8ae4f6fac58f431ec0a02aa2372d3d75ebabd25490d87dff5eabd633` |
  | `tools/below101/below70/settle88.py` (runs the two scripts above on another solid; unchanged since version 1.1.0; not taken) | `4f83e05d8e964596d822ed643dbf9bd34acd45d70ced344ca85850da6d219376` |

- `solid.json.gz` has the points, the 116 triangles, the 66 polygons and the 50 flat edges of the
  file above, unchanged, and a list of names for the 60 points (the frame `c`, `r1`, `r2`, `d`;
  `0:` and `1:` for the two larger caps, with the names `r`, `l`, `w_H2`, `H_1` to `H_6` and `F1`
  to `F12` of the working files; `2:` and `3:` for the two smaller caps, `v3` to `v9`). The note
  and the separate data of the two caps in the original file were dropped. It is packed with a
  fixed time stamp, so its SHA-256
  (`41f3a860ea2010b1f8f28b35ed1c4bc83d4162b5e5a19364211464f790f4b4a5`) differs from the one above.
- `whole/paths.jsonl.gz` is `paths_L20.jsonl` packed with a fixed time stamp; the SHA-256 above is
  that of the unpacked list, which `certify.py` and `count.py` record in their summaries.
- `whole/certify.py` and `whole/count.py` are the files of `vertex62/faces78/whole/` (version
  1.1.0) with the first lines of their descriptions, the names and numbers of the solid and the
  work folder replaced; the computation is the same, with the line marked `FINER GRID`. `diff`
  against the files of `vertex62/faces78/whole/` shows exactly this.
- In the private repository the same checks were run by `settle88.py`, which writes copies of
  `certify88.py` and `count88.py` with only the file names replaced. There the interval check
  was made in two passes: `certify88.py` as it is certified 12,349 of the 16,724 paths, and a
  copy with the finer grid certified the other 4,375. Here all 16,724 paths are tested with the
  finer grid in one run.
- `whole/certify.json` and `whole/count.json` were written here on 2026-12-25 by
  `make vertex60-faces66-whole-certify` and `make vertex60-faces66-whole-count`. The numbers
  agree with the summaries of the private repository
  (`output/below101/below70/poly60/j66/certify88.json`, `count88.json`), where the count was
  made with `spanning_tree_zdd` at commit `5cac995` of CountingNonoverlappingUnfoldings; here it
  is the commit that `make deps` fetches.
- `convex.py`, `numbering.py` and `mope_enum/` are not copied again; the ones of
  `vertex70/faces88/whole/` are used.
- Left out: the programs that built the caps and the solid and searched for them, the first-order
  model used in that search, the search that found the list (`cpp/solid_loop`), the other solids
  with 60 vertices made on the way (with 116, 80, 76, 72 and 70 faces), a second list of paths for
  this solid and a second implementation of the check (`tools/below101/independent/` there;
  `docs/vertex60-faces66-whole.md`, section 7), the record of the exchanges with GPT-6.3-Astra,
  and the Japanese notes (`docs/below101.md`, sections 17.18 and 17.19, from which
  `docs/vertex60-faces66-whole.md` was written).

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
