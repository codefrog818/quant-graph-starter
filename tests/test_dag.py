from graphkit import DAG
from graphkit.nodes import Node

class A(Node):
    async def load_inputs(self, store): return {}
    def compute(self, inputs): return 1
    async def publish(self, store, value): return self.stamp(value)

def test_dag_topo():
    a, b, c = A("a"), A("b"), A("c")
    b.deps.append(a); a.children.append(b)
    c.deps.append(b); b.children.append(c)
    dag = DAG([a])
    order = [n.name for n in dag.topo()]
    assert order == ["a","b","c"]
