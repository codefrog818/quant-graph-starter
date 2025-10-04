from __future__ import annotations
from typing import Dict, Any
import random, time
from graphkit.nodes import Node, Value
from graphkit.reconcile import reconcile_values
from graphkit.publish import RedisPublisher

class MarketDataNode(Node):
    def __init__(self, name: str, price_key: str):
        super().__init__(name, deps=[])
        self.price_key = price_key
        self._price = 100.0

    async def load_inputs(self, store) -> Dict[str, Any]:
        # Simulate external tick
        self._price += random.uniform(-0.2, 0.2)
        return {"price": self._price}

    def compute(self, inputs: Dict[str, Any]) -> Any:
        return inputs["price"]

    async def publish(self, store, value) -> Value:
        stamped = self.stamp(value)
        store.set(f"graph:node:{self.name}", stamped.model_dump())
        return stamped

class CarrySignalPrimary(Node):
    def __init__(self, name: str, dep: Node):
        super().__init__(name, deps=[dep])

    async def load_inputs(self, store) -> Dict[str, Any]:
        parent = self.deps[0].name
        md = store.get(f"graph:node:{parent}")
        return {"price": md["value"]}

    def compute(self, inputs: Dict[str, Any]) -> Any:
        return inputs["price"] * 0.01

    async def publish(self, store, value) -> Value:
        stamped = self.stamp(value)
        store.set(f"graph:node:{self.name}", stamped.model_dump())
        return stamped

class CarrySignalSecondary(CarrySignalPrimary):
    def compute(self, inputs: Dict[str, Any]) -> Any:
        return inputs["price"] * 0.01 + 1e-5

class ReconcileNode(Node):
    def __init__(self, name: str, primary: Node, secondary: Node):
        super().__init__(name, deps=[primary, secondary])

    async def load_inputs(self, store) -> Dict[str, Any]:
        p = store.get(f"graph:node:{self.deps[0].name}")
        s = store.get(f"graph:node:{self.deps[1].name}")
        return {"primary": p["value"], "secondary": s["value"]}

    def compute(self, inputs: Dict[str, Any]) -> Any:
        val, degraded = reconcile_values(inputs["primary"], inputs["secondary"])
        return {"value": val, "degraded": degraded}

    async def publish(self, store, value) -> Value:
        stamped = self.stamp(value)
        store.set(f"graph:node:{self.name}", stamped.model_dump())
        return stamped

class PublisherNode(Node):
    def __init__(self, name: str, dep: Node):
        super().__init__(name, deps=[dep])
        self.publisher = RedisPublisher()

    async def load_inputs(self, store) -> Dict[str, Any]:
        v = store.get(f"graph:node:{self.deps[0].name}")
        return {"signal": v["value"]["value"], "degraded": v["value"]["degraded"]}

    def compute(self, inputs: Dict[str, Any]) -> Any:
        return {"signal": inputs["signal"], "degraded": inputs["degraded"], "ts": time.time()}

    async def publish(self, store, value) -> Value:
        stamped = self.stamp(value)
        store.set(f"graph:node:{self.name}", stamped.model_dump())
        self.publisher.publish(store, self.name, stamped.model_dump())
        return stamped
