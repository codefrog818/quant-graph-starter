from __future__ import annotations
from typing import Optional
import msgpack
from dataclasses import dataclass

@dataclass
class InMemoryStore:
    data: dict

    def __init__(self):
        self.data = {}

    def set(self, key: str, value: dict):
        self.data[key] = value

    def get(self, key: str) -> Optional[dict]:
        return self.data.get(key)

    def publish(self, channel: str, payload: dict):
        # no-op in memory
        pass

try:
    import redis
except ImportError:
    redis = None

class RedisStore:
    def __init__(self, host="localhost", port=6379, db=0, prefix="graph"):
        if redis is None:
            raise RuntimeError("redis package not installed")
        self.r = redis.Redis(host=host, port=port, db=db)
        self.prefix = prefix

    def key(self, name: str) -> str:
        return f"{self.prefix}:node:{name}"

    def set(self, key: str, value: dict):
        self.r.set(key, msgpack.dumps(value))

    def get(self, key: str):
        raw = self.r.get(key)
        return msgpack.loads(raw) if raw else None

    def publish(self, channel: str, payload: dict):
        self.r.publish(f"{self.prefix}:{channel}", msgpack.dumps(payload))
