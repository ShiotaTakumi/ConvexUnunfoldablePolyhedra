"""Run the ZDD binary of CountingNonoverlappingUnfoldings (Phase 4 + 5), read only.

`make deps` fetches that repository at a fixed commit into third_party/ and builds the binary
there; nothing in it is modified. Its location can be overridden with the environment variable
COUNTING_REPO.

  spanning_tree_zdd <graph.grh> [<edge_sets.jsonl>]
    Phase 4: ZDD of all spanning trees (cut edges) of the graph.
    Phase 5: for every line {"edges": [...]}, remove the trees in which none of those edges is
             cut (all of them glued), i.e. the trees whose unfolding contains that partial
             unfolding.
"""

import json
import os
import subprocess
from pathlib import Path


def binary_path():
    default = Path(__file__).resolve().parents[2] / "third_party" / "CountingNonoverlappingUnfoldings"
    repo = Path(os.environ.get("COUNTING_REPO", default))
    exe = repo / "cpp" / "spanning_tree_zdd" / "build" / "spanning_tree_zdd"
    if not exe.exists():
        raise FileNotFoundError(f"{exe} not found (run `make deps`, or set COUNTING_REPO)")
    return exe


def run(grh, edge_sets=None, quiet=True):
    cmd = [str(binary_path()), str(grh)]
    if edge_sets is not None:
        cmd.append(str(edge_sets))
    proc = subprocess.run(cmd, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL if quiet else None, text=True, check=True)
    out = json.loads(proc.stdout)
    res = {
        "vertices": out["vertices"],
        "edges": out["edges"],
        "spanning_tree_count": out["phase4"]["spanning_tree_count"],
        # count_time_ms was dropped from the output in Counting commit 7273fb8 (2026-02-20).
        "phase4_ms": out["phase4"]["build_time_ms"] + out["phase4"].get("count_time_ms", 0.0),
    }
    if out["phase5"]["filter_applied"]:
        res["num_lines"] = out["phase5"]["num_mopes"]
        res["non_overlapping_count"] = out["phase5"]["non_overlapping_count"]
        res["phase5_ms"] = out["phase5"]["subset_time_ms"]
    return res
