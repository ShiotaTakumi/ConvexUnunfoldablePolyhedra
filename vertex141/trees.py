"""Enumerate the spanning trees of the dual graph of a weak cap that contain the guard edge."""
from functools import lru_cache
from itertools import combinations


@lru_cache(maxsize=None)
def enumerate_trees(dual, guard):
    core = [i for i in range(len(dual)) if i != guard]
    assert len(core) == 20
    trees = []
    for subset in combinations(core, 12):
        parents = list(range(13))

        def root(x):
            while parents[x] != x:
                x = parents[x]
            return x

        for e in subset:
            a, b = dual[e]
            a, b = root(a), root(b)
            if a == b:
                break
            parents[a] = b
        else:
            trees.append((1 << guard) | sum(1 << e for e in subset))
    edge_masks = [0] * len(dual)
    for pos, mask in enumerate(trees):
        for e in range(len(dual)):
            if mask & (1 << e):
                edge_masks[e] |= 1 << pos
    return len(trees), tuple(edge_masks)
