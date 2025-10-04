import time

class Metrics:
    def __init__(self):
        self.records = []

    def record(self, name: str, **kv):
        self.records.append((time.time(), name, kv))
