# compare_rebalance.py
from consistent_hash import ConsistentHashRing
from shards import stable_hash

keys = [f"user-{i}" for i in range(10_000)]
moved_mod = sum(stable_hash(k) % 4 != stable_hash(k) % 5 for k in keys)

ring = ConsistentHashRing([f"shard_{i}" for i in range(4)])
before = {k: ring.get_node(k) for k in keys}
ring.add_node("shard_4")
moved_ring = sum(before[k] != ring.get_node(k) for k in keys)

print(f"hash % N   (4 -> 5 shards): {moved_mod / len(keys):.1%} of keys moved")
print(f"consistent (4 -> 5 shards): {moved_ring / len(keys):.1%} of keys moved")
