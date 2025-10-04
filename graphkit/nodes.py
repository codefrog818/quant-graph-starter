from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict, Sequence
from pydantic import BaseModel
import time

class Value(BaseModel):
    value: Any
    ts: float
    version: int

class Node(ABC):
    def __init__(self, name: str, deps: Sequence['Node']|None=None):
        self.name = name
        self.deps = list(deps or [])
        self.children: list['Node'] = []
        for d in self.deps:
            d.children.append(self)
        self.dirty: bool = True
        self.version: int = 0

    @abstractmethod
    async def load_inputs(self, store) -> Dict[str, Any]:
        """Async I/O: read from deps or external data/DB."""

    @abstractmethod
    def compute(self, inputs: Dict[str, Any]) -> Any:
        """CPU-bound part. Keep it pure if possible."""

    @abstractmethod
    async def publish(self, store, value: Any) -> Value:
        """Write to store and return stamped Value"""

    def mark_dirty(self):
        self.dirty = True

    def stamp(self, v) -> Value:
        self.version += 1
        return Value(value=v, ts=time.time(), version=self.version)

class IONodesMixin:
    """Helpers for I/O nodes."""
    pass

class CPUNodesMixin:
    """Helpers for CPU nodes."""
    pass
