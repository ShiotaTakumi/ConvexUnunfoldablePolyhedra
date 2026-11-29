"""A small real cap (frame + parts) listed exactly in the first-order model, seen on its frame.

project(builder, frame_names) lists every rooted forest without a first-order overlap (durer.fo,
exact) and returns the set of the parents of the frame vertices that occur, with multiplicities.
"""
import collections
from durer import recipe


def project(builder, frame_names, node_limit=None):
    cap = recipe.to_cap(builder.rows)
    count, nodes, stopped, found = cap.nonoverlapping(collect=True, node_limit=node_limit)
    idx = [builder.index(n) for n in frame_names]
    pat = collections.Counter(tuple(builder.names[par[i]] for i in idx) for par in found)
    return count, stopped, pat, cap
