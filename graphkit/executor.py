from __future__ import annotations
import asyncio, concurrent.futures
from typing import Iterable
from .nodes import Node
from .dag import DAG
from .monitoring import Metrics

class Orchestrator:
    def __init__(self, dag: DAG, store, process_workers: int=2):
        self.dag = dag
        self.store = store
        self.metrics = Metrics()
        self.proc_pool = concurrent.futures.ProcessPoolExecutor(max_workers=process_workers)

    async def _run_node(self, node: Node):
        inputs = await node.load_inputs(self.store)
        loop = asyncio.get_running_loop()
        value = await loop.run_in_executor(self.proc_pool, node.compute, inputs)
        stamped = await node.publish(self.store, value)
        self.metrics.record("node_done", node=node.name, version=stamped.version)

    async def incremental(self, changed_nodes: Iterable[Node]):
        self.dag.propagate_dirty(changed_nodes)
        batch = [n for n in self.dag.topo() if n.dirty]
        for n in batch:
            n.dirty = False
        await asyncio.gather(*[self._run_node(n) for n in batch])

    async def close(self):
        self.proc_pool.shutdown(wait=True)
