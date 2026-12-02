"""Count spanning trees and remove those containing any forbidden path."""
from functools import cache


def edge_order(edges):
    """Arrange the edges to keep the number of active vertices small."""
    unseen_edges = set(edges)
    unseen_vertices = set().union(*map(set, edges))
    result = []
    while unseen_edges:
        candidates = []
        for edge in sorted(unseen_edges):
            added = set(edge) & unseen_vertices
            remaining = set().union(*(set(e) for e in unseen_edges - {edge}))
            active = remaining - (unseen_vertices - added)
            candidates.append((len(active), len(added), edge))
        _, _, edge = min(candidates)
        unseen_edges.remove(edge)
        unseen_vertices.difference_update(edge)
        result.append(edge)
    return result


class EdgeFamilies:
    """Represent sets of edge sets, with 0 the empty family and 1 the family {∅}."""
    def __init__(self):
        self.nodes = [None, None]
        self.index = {}

    def node(self, edge, omit, keep):
        if keep == 0:
            return omit
        key = (edge, omit, keep)
        if key not in self.index:
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def all_trees(self, n, edges):
        n_edges = len(edges)
        first = [n_edges] * n
        last = [-1] * n
        for i, edge in enumerate(edges):
            for u in edge:
                first[u] = min(first[u], i)
                last[u] = i
        assert all(i >= 0 for i in last)
        layers = []
        for i, edge in enumerate(edges):
            active = [u for u in range(n) if first[u] <= i <= last[u]]
            new = [u for u in active if first[u] == i]
            leaving = [u for u in active if last[u] == i]
            prev = [u for u in active if u not in new]
            after = [u for u in active if u not in leaving]
            layers.append((prev, new, after))

        @cache
        def walk(i, partition):
            prev, new, after = layers[i]
            old = dict(zip(prev, partition))
            old.update({u: u for u in new})

            def advance(group):
                full = set(group.values())
                remaining = {group[u] for u in after}
                if i == n_edges - 1:
                    return int(len(full) == 1)
                if remaining != full:
                    return 0
                label = {}
                normalized = tuple(label.setdefault(group[u], u) for u in after)
                return walk(i + 1, normalized)

            omit = advance(old)
            u, v = edges[i]
            if old[u] == old[v]:
                return omit
            merged = {w: old[u] if x == old[v] else x for w, x in old.items()}
            keep = advance(merged)
            return self.node(i, omit, keep)

        root = walk(0, ())
        state_count = walk.cache_info().currsize
        walk.cache_clear()
        return root, state_count

    def avoid(self, root, path):
        @cache
        def walk(node, path_index):
            if path_index == len(path):
                return 0
            if node <= 1:
                return node
            edge, omit, keep = self.nodes[node]
            next_required = path[path_index]
            if edge > next_required:
                return node
            if edge == next_required:
                return self.node(edge, omit, walk(keep, path_index + 1))
            return self.node(edge, walk(omit, path_index), walk(keep, path_index))

        result = walk(root, 0)
        walk.cache_clear()
        return result

    def count(self, root):
        @cache
        def walk(node):
            if node <= 1:
                return node
            _, omit, keep = self.nodes[node]
            return walk(omit) + walk(keep)

        result = walk(root)
        walk.cache_clear()
        return result


def tree_cover(n, dual_edges, forbidden):
    edges = edge_order(dual_edges)
    index = {edge: i for i, edge in enumerate(edges)}
    paths = [sorted(index[edge] for i, edge in enumerate(dual_edges) if (mask >> i) & 1) for mask in forbidden]
    families = EdgeFamilies()
    root, states = families.all_trees(n, edges)
    total = families.count(root)
    for path in paths:
        root = families.avoid(root, path)
    return total, families.count(root), states, len(families.nodes) - 2
