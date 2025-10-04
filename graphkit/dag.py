from __future__ import annotations
from typing import Iterable, List
from collections import deque
import networkx as nx
from .nodes import Node

class DAG:
    def __init__(self, roots: Iterable[Node]):
        self.roots = list(roots)
        self.all_nodes = self._collect_nodes(self.roots)
        self._nx = self._to_networkx(self.all_nodes)

    def _collect_nodes(self, roots: Iterable[Node]) -> List[Node]:
        seen, out = set(), []
        def dfs(n: Node):
            if n in seen: return
            seen.add(n); out.append(n)
            for c in n.children:
                dfs(c)
        for r in roots:
            dfs(r)
        return out

    def _to_networkx(self, nodes: Iterable[Node]):
        g = nx.DiGraph()
        for n in nodes:
            g.add_node(n.name, node=n)
        for n in nodes:
            for c in n.children:
                g.add_edge(n.name, c.name)
        if not nx.is_directed_acyclic_graph(g):
            raise ValueError("Graph must be a DAG")
        return g

    def topo(self) -> List[Node]:
        order = list(nx.topological_sort(self._nx))
        name2node = {n.name: n for n in self.all_nodes}
        return [name2node[n] for n in order]

    def propagate_dirty(self, changed: Iterable[Node]):
        q = deque(changed)
        visited = set()
        while q:
            n = q.popleft()
            if n in visited: continue
            visited.add(n)
            n.mark_dirty()
            for c in n.children:
                q.append(c)
