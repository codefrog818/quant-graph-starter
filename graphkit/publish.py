from __future__ import annotations

class Publisher:
    def publish(self, store, node_name: str, value):
        raise NotImplementedError

class RedisPublisher(Publisher):
    def publish(self, store, node_name: str, value):
        payload = {"node": node_name, "value": value}
        store.publish("signals", payload)
