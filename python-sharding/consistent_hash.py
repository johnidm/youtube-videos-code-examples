# consistent_hash.py
import bisect
from shards import stable_hash


class ConsistentHashRing:
    def __init__(self, nodes: list[str], vnodes: int = 100):
        self.vnodes, self.ring = vnodes, []  # sorted list of (hash, node)
        for n in nodes:
            self.add_node(n)

    def add_node(self, node: str):
        for v in range(self.vnodes):
            bisect.insort(self.ring, (stable_hash(f"{node}#{v}"), node))

    def get_node(self, key: str) -> str:
        i = bisect.bisect(self.ring, (stable_hash(key), "")) % len(self.ring)
        return self.ring[i][1]
