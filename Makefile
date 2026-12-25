# Build, regenerate data, check. See README.md for what each target shows.
PY := PYTHONPATH=python python3
BIN := cpp/mope_search/build/mope_search

# The ZDD code (TdZdd, SpanningTree, UnfoldingFilter) is taken from the public repository
# CountingNonoverlappingUnfoldings at a fixed commit; `make deps` fetches and builds it. TdZdd and
# frontier_basic_tdzdd are submodules of that repository, pinned by that commit; they are fetched
# over https.
COUNTING_URL := https://github.com/ShiotaTakumi/CountingNonoverlappingUnfoldings.git
COUNTING_COMMIT := d77be67933149f510d3771762fdafdf9c9604a8d
COUNTING_REPO ?= $(abspath third_party/CountingNonoverlappingUnfoldings)
export COUNTING_REPO

all: build data check

deps:
	@test -d "$(COUNTING_REPO)/.git" || git clone $(COUNTING_URL) "$(COUNTING_REPO)"
	git -C "$(COUNTING_REPO)" checkout --quiet $(COUNTING_COMMIT)
	git -C "$(COUNTING_REPO)" -c url."https://github.com/".insteadOf="git@github.com:" submodule update --init lib/tdzdd lib/frontier_basic_tdzdd
	cmake -S "$(COUNTING_REPO)/cpp/spanning_tree_zdd" -B "$(COUNTING_REPO)/cpp/spanning_tree_zdd/build" -DCMAKE_BUILD_TYPE=Release > /dev/null
	cmake --build "$(COUNTING_REPO)/cpp/spanning_tree_zdd/build" > /dev/null
	@echo "CountingNonoverlappingUnfoldings at $$(git -C "$(COUNTING_REPO)" rev-parse HEAD)"

build:
	@test -x "$(COUNTING_REPO)/cpp/spanning_tree_zdd/build/spanning_tree_zdd" || $(MAKE) deps
	$(MAKE) -C cpp/mope_search
	$(MAKE) -C cpp/survivor_loop all
	$(MAKE) -C cpp/fo_search all

# Regenerate data/template/ from the originals in incoming/.
data:
	$(PY) -m durer.export_template
	$(PY) -m durer.cells export

# Exact checks of the template and of the counting setup, and the consistency check of the
# unfolding code (fans around the 68 interior vertices at s = 1, 1024 bits).
check: build
	$(PY) -m durer.check_template --out output/template/checks.txt
	@$(PY) -m durer.export_template --out-dir build/check_data >/dev/null; \
	  for f in template.json mesh.txt polyhedron.grh forced_rim.jsonl; do \
	    cmp -s build/check_data/$$f data/template/$$f || { echo "FAIL  data/template/$$f is out of date (run make data)"; exit 1; }; \
	  done; echo "PASS  data/template/ is up to date"
	$(PY) -m durer.count_trees --out output/template/spanning_trees.json
	@$(BIN) --mesh data/template/mesh.txt --squeeze-log2 0 --prec 1024 --check-fans > output/template/fans_K0_P1024.json \
	  && echo "PASS  fans: the developed turn matches the angle defect at all 68 interior vertices (s = 1, 1024 bits)" \
	  || { echo "FAIL  fans check"; exit 1; }
	$(PY) -m durer.cells check --out output/cells/checks.txt
	@$(PY) -m durer.cells export --out-root build/check_cells --quiet; \
	  for k in 0 1 2 3; do for f in template.json mesh.txt polyhedron.grh forced_rim.jsonl; do \
	    cmp -s build/check_cells/cell$$k/$$f data/cells/cell$$k/$$f || { echo "FAIL  data/cells/cell$$k/$$f is out of date (run make data)"; exit 1; }; \
	  done; done; echo "PASS  data/cells/ is up to date"

# The first-order model (docs/small.md) against the brute force on small caps: the number of
# first-order nonoverlapping forests of the first 8 rows (exact) and of the first 12 rows (fo_zdd).
check-fo: build
	@$(PY) -m durer.fo count --rows 8 | grep -q '"first_order_nonoverlapping": 187' \
	  && echo "PASS  first-order model, exact: 187 nonoverlapping forests on the first 8 rows (as output/proof/smalltest_n8.json)" \
	  || { echo "FAIL  first-order count on 8 rows"; exit 1; }
	@$(PY) -m durer.fo table --rows 12 --out build/check_fo12 >/dev/null; \
	  cpp/survivor_loop/build/fo_zdd --grh build/check_fo12/polyhedron.grh --table build/check_fo12/table.txt \
	    --out-dir build/check_fo12 --all-valid 100000000 --quiet --batch 8 \
	  | grep -q '"remaining": "0".*"nonoverlapping_found": 12138' \
	  && echo "PASS  fo_zdd: 12138 nonoverlapping forests on the first 12 rows (as output/proof/smalltest_n12.json)" \
	  || { echo "FAIL  fo_zdd count on 12 rows"; exit 1; }
	@$(PY) -m durer.unit game | grep -q '^alive with the 5 detectors: 0$$' \
	  && echo "PASS  frame game: the frame of the 44-vertex cap (durer.unit) has no forest left with its 5 detectors" \
	  || { echo "FAIL  frame game on the frame of durer.unit"; exit 1; }

# A second, smaller set of clauses for the computer part of the proof (docs/small.md, section 2):
# fo_zdd finds the clauses on the template (about 1 minute), durer.certify checks them on the four
# cells for all 0 < s <= 2^-72, and durer.cover checks that they leave no rooted forest.
small: build
	$(PY) -m durer.fo table --out build/fo/full
	@mkdir -p build/fo/full/zdd output/small/cover984
	cpp/survivor_loop/build/fo_zdd --grh build/fo/full/polyhedron.grh --table build/fo/full/table.txt \
	  --out-dir build/fo/full/zdd --batch 8 --per-sample 3 --quiet > output/small/cover984/fo_zdd_summary.json
	cp build/fo/full/zdd/clauses.jsonl output/small/cover984/leaves.jsonl
	cp build/fo/full/zdd/paths.jsonl output/small/cover984/seeds.jsonl
	@for k in 0 1 2 3; do \
	  $(PY) -m durer.certify --template-json data/cells/cell$$k/template.json \
	    --leaves output/small/cover984/leaves.jsonl --seeds output/small/cover984/seeds.jsonl --s0-log2 72 \
	    --out output/small/cover984/certificate_s72_cell$$k.json || exit 1; \
	done
	$(PY) -m durer.cover --leaves output/small/cover984/leaves.jsonl --seeds output/small/cover984/seeds.jsonl \
	  --work output/small/cover984/cover --out output/small/cover984/cover.json

# Three solids with readable coordinates (docs/coordinates.md): the cap built from parts
# (durer.gadget), the cap of the rule table (durer.axis) and the parts cap with coarser scales
# (tools/small/descend.py), each rounded to the scales of the template, with fo_zdd, durer.certify and durer.cover on the cap, then the four cells of the solid
# with the exact convexity checks and durer.certify on every cell (about 5 minutes each).
simple: build
	$(PY) -m durer.gadget certify --gap 1 --out output/small/parts/cap71
	$(PY) -m durer.axis certify --rules output/small/simple/rules.json --out output/small/simple/cap71
	$(PY) tools/small/certify_descend.py --state output/small/shallow/exponents.json --out output/small/shallow
	@for d in parts simple shallow; do \
	  s0=128; if [ $$d = shallow ]; then s0=40; fi; \
	  cp output/small/$$d/cap71/fo_zdd/clauses.jsonl output/small/$$d/leaves.jsonl; \
	  cp output/small/$$d/cap71/fo_zdd/paths.jsonl output/small/$$d/seeds.jsonl; \
	  $(PY) -m durer.solid_of --template-json output/small/$$d/cap71/cap/template.json \
	    --out-root output/small/$$d/solid --leaves output/small/$$d/leaves.jsonl \
	    --seeds output/small/$$d/seeds.jsonl --s0-log2 $$s0 || exit 1; \
	done

# A smaller cap (docs/small.md, sections 6-8): 41 interior vertices, a solid with 168 vertices.
# The cap is rounded to the scales of the template; fo_zdd, durer.certify (0 < s <= 2^-128),
# the four cells of the solid with the exact convexity checks, and durer.cover (about 2 minutes).
# Then the same cap with coarser exponents (0 < s <= 2^-40, about 3 minutes).
unit: build
	$(PY) -m durer.unit certify --out output/small/unit --s0-log2 128
	$(PY) -m durer.certify_selftest --template-json output/small/unit/solid/cell0/template.json --forests 2 \
	  --out output/small/unit/selftest/certify_selftest_cell0.json
	$(PY) -m durer.unit certify --shallow --out output/small/unit_shallow --s0-log2 40
	$(PY) -m durer.stl --template-json output/small/unit/cap/template.json --out output/small/unit/stl > /dev/null
	$(PY) -m durer.viewer --template-json output/small/unit/cap/template.json --out output/small/unit/stl/solid.html

# The 44-vertex cap without one of its interior vertices has a rooted forest without overlap in
# the first-order model: each recorded forest is tested exactly (about three minutes).
unit-removal:
	$(PY) tools/small/unit_removal.py check

# The computer part of the proof in docs/proof.md (about 20 minutes): the certificates of the
# clauses for the four cells, for all 0 < s <= 2^-128, and the exact cover by the ZDD.
proof: build
	@for k in 0 1 2 3; do \
	  $(PY) -m durer.certify --template-json data/cells/cell$$k/template.json \
	    --leaves output/proof/leaves.jsonl --seeds output/proof/seeds.jsonl --s0-log2 128 \
	    --out output/proof/certificate_cell$$k.json || exit 1; \
	done
	$(PY) -m durer.cover

# Checks that are not part of the proof: exhaustive tests on small caps, the certificate against
# exact unfoldings, the displacement identity, and the cover on sampled forests.
proof-selftest: build
	$(PY) -m durer.smalltest --rows 8 --out output/proof/smalltest_n8.json
	$(PY) -m durer.smalltest --rows 10 --out output/proof/smalltest_n10.json
	$(PY) -m durer.certify_selftest --template-json data/cells/cell0/template.json --forests 2 --out output/proof/selftest_cell0.json
	$(PY) -m durer.identity_selftest --template-json data/cells/cell1/template.json --forests 3 --digits 600 --out output/proof/identity_selftest_cell1.json
	$(PY) -m durer.cover_selftest output/proof/cover_samples/samples.jsonl --out output/proof/cover_selftest.json

# The 141-vertex solid (docs/vertex141.md; about 15 seconds). Needs python-flint and drat-trim;
# set PY141 to a Python that has python-flint (see README.md).
PY141 ?= python3
vertex141:
	cd vertex141 && $(PY141) verify.py

# The frame of the 141-vertex solid recomputed from the shape of the caps (needs mpmath; not part
# of the argument).
vertex141-design:
	cd vertex141 && $(PY141) design.py

# The 132-vertex solid (about 15 seconds). Needs python-flint and drat-trim; set PY132 to a
# Python that has python-flint (see README.md).
PY132 ?= python3
vertex132:
	cd vertex132 && $(PY132) verify.py

# The frame of the 132-vertex solid recomputed from the shape of the caps (needs mpmath; not part
# of the argument).
vertex132-design:
	cd vertex132 && $(PY132) design.py

# The 118-vertex solid (about 25 seconds). Needs python-flint and drat-trim; set PY118 to a
# Python that has python-flint (see README.md).
PY118 ?= python3
vertex118:
	cd vertex118 && $(PY118) verify.py

# The frame of the 118-vertex solid recomputed from the shape of the caps (needs mpmath; not part
# of the argument).
vertex118-design:
	cd vertex118 && $(PY118) design.py

# The 101-vertex solid (about 20 seconds). Needs python-flint and drat-trim; set PY101 to a
# Python that has python-flint (see README.md).
PY101 ?= python3
vertex101:
	cd vertex101 && $(PY101) verify.py

# The 100-vertex solid (docs/vertex100.md; about 20 seconds). Needs python-flint and the ZDD tool
# cpp/survivor_loop of this repository (built here if it is missing); set PY100 to a Python that
# has python-flint (see README.md). drat-trim is not needed.
PY100 ?= python3
vertex100:
	@test -x cpp/survivor_loop/build/survivor_loop || $(MAKE) build
	cd vertex100 && $(PY100) verify.py

# Rebuilds the weak-cap template of the 100-vertex solid from that of the 118-vertex solid and
# prints the angles of its frame (standard library only; not part of the argument).
vertex100-design:
	cd vertex100 && $(PY100) design.py

# The 100-vertex solid with 120 faces (docs/vertex100-faces120.md; about 30 seconds). Needs what
# `make vertex100` needs.
vertex100-faces120:
	@test -x cpp/survivor_loop/build/survivor_loop || $(MAKE) build
	cd vertex100/faces120 && $(PY100) verify.py

# The greedy search for the flat edges of the solid with 120 faces (about a quarter of an hour;
# not part of the argument). It writes the files of vertex100/faces120/ again.
vertex100-faces120-search:
	@test -x cpp/survivor_loop/build/fo_zdd || $(MAKE) build
	cd vertex100/faces120 && $(PY100) search.py

# The 70-vertex solid (docs/vertex70.md; about 15 seconds). Its two cap templates are due to
# Erik D. Demaine (incoming/demaine-a5c5464/). Needs what `make vertex100` needs.
vertex70:
	@test -x cpp/survivor_loop/build/survivor_loop || $(MAKE) build
	cd vertex70 && $(PY100) verify.py

# Rebuilds the strong cap and the recipe of the 70-vertex solid from the tables of
# incoming/demaine-a5c5464/ and prints the angles of its frame (standard library only; not part of
# the argument).
vertex70-design:
	cd vertex70 && $(PY100) design.py

# The 70-vertex solid with 88 faces (docs/vertex70-faces88.md; about 20 seconds). Needs what
# `make vertex100` needs.
vertex70-faces88:
	@test -x cpp/survivor_loop/build/survivor_loop || $(MAKE) build
	cd vertex70/faces88 && $(PY100) verify.py

# The greedy search for the flat edges of the solid with 88 faces (about ten minutes; not part of
# the argument). It writes the files of vertex70/faces88/ again.
vertex70-faces88-search:
	@test -x cpp/survivor_loop/build/fo_zdd || $(MAKE) build
	cd vertex70/faces88 && $(PY100) search.py

# The 70-vertex solid with 88 faces, checked as a whole, without the lemmas on cells
# (docs/vertex70-faces88-whole.md). Set PYWHOLE to a Python that has mpmath.
PYWHOLE ?= python3

# The 88 polygons are exactly the faces of the convex hull of the 70 points (exact rationals;
# standard library only; about 1 second).
vertex70-faces88-convex:
	$(PYWHOLE) vertex70/faces88/whole/convex.py vertex70/faces88/solid.json.gz

# The two end faces of each of the 107,706 listed paths overlap (interval arithmetic, 4096 bits;
# about 11 minutes on 28 cores, about 5 core-hours).
vertex70-faces88-whole-certify:
	cd vertex70/faces88/whole && $(PYWHOLE) certify.py

# No spanning tree of the graph of the solid avoids all listed paths (spanning_tree_zdd of
# CountingNonoverlappingUnfoldings; about 14 minutes, one core).
vertex70-faces88-whole-count:
	@test -x "$(COUNTING_REPO)/cpp/spanning_tree_zdd/build/spanning_tree_zdd" || $(MAKE) deps
	cd vertex70/faces88/whole && PYTHONPATH=../../../python $(PYWHOLE) count.py

vertex70-faces88-whole: vertex70-faces88-convex vertex70-faces88-whole-certify vertex70-faces88-whole-count

# The 62-vertex solid with 78 faces, checked as a whole in the same way (docs/vertex62-faces78-whole.md).
# convex.py, numbering.py and mope_enum/ are those of vertex70/faces88/whole/.

# The 78 polygons are exactly the faces of the convex hull of the 62 points (exact rationals; about 1 second).
vertex62-faces78-convex:
	$(PYWHOLE) vertex70/faces88/whole/convex.py vertex62/faces78/solid.json.gz

# The two end faces of each of the 34,812 listed paths overlap (interval arithmetic, 4096 bits;
# about 5 minutes on 28 cores).
vertex62-faces78-whole-certify:
	cd vertex62/faces78/whole && $(PYWHOLE) certify.py

# No spanning tree of the graph of the solid avoids all listed paths (spanning_tree_zdd of
# CountingNonoverlappingUnfoldings; about 10 minutes, one core).
vertex62-faces78-whole-count:
	@test -x "$(COUNTING_REPO)/cpp/spanning_tree_zdd/build/spanning_tree_zdd" || $(MAKE) deps
	cd vertex62/faces78/whole && PYTHONPATH=../../../python $(PYWHOLE) count.py

vertex62-faces78-whole: vertex62-faces78-convex vertex62-faces78-whole-certify vertex62-faces78-whole-count

# The 60-vertex solid with 66 faces, checked as a whole in the same way (docs/vertex60-faces66-whole.md).
# convex.py, numbering.py and mope_enum/ are those of vertex70/faces88/whole/.

# The 66 polygons are exactly the faces of the convex hull of the 60 points (exact rationals; about 1 second).
vertex60-faces66-convex:
	$(PYWHOLE) vertex70/faces88/whole/convex.py vertex60/faces66/solid.json.gz

# The two end faces of each of the 16,724 listed paths overlap (interval arithmetic, 4096 bits;
# about 3 minutes on 28 cores).
vertex60-faces66-whole-certify:
	cd vertex60/faces66/whole && $(PYWHOLE) certify.py

# No spanning tree of the graph of the solid avoids all listed paths (spanning_tree_zdd of
# CountingNonoverlappingUnfoldings; about 3 minutes, one core).
vertex60-faces66-whole-count:
	@test -x "$(COUNTING_REPO)/cpp/spanning_tree_zdd/build/spanning_tree_zdd" || $(MAKE) deps
	cd vertex60/faces66/whole && PYTHONPATH=../../../python $(PYWHOLE) count.py

vertex60-faces66-whole: vertex60-faces66-convex vertex60-faces66-whole-certify vertex60-faces66-whole-count

.PHONY: all deps build data check check-fo small simple unit unit-removal proof proof-selftest vertex141 vertex141-design vertex132 vertex132-design vertex118 vertex118-design vertex101 vertex100 vertex100-design vertex100-faces120 vertex100-faces120-search vertex70 vertex70-design vertex70-faces88 vertex70-faces88-search vertex70-faces88-convex vertex70-faces88-whole-certify vertex70-faces88-whole-count vertex70-faces88-whole vertex62-faces78-convex vertex62-faces78-whole-certify vertex62-faces78-whole-count vertex62-faces78-whole vertex60-faces66-convex vertex60-faces66-whole-certify vertex60-faces66-whole-count vertex60-faces66-whole
