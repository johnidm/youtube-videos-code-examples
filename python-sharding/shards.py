# shards.py
import hashlib, sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

SCHEMA = """CREATE TABLE IF NOT EXISTS todos (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL,
    done INTEGER NOT NULL DEFAULT 0)"""
INDEX = "CREATE INDEX IF NOT EXISTS idx_todos_user ON todos (user_id)"


def stable_hash(key: str) -> int:
    # Python's hash() is randomized per process; sha256 is the same everywhere.
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")


class ShardRouter:
    def __init__(self, data_dir: str, num_shards: int = 4):
        self.paths = [Path(data_dir) / f"shard_{i}.db" for i in range(num_shards)]
        for p in self.paths:
            p.parent.mkdir(parents=True, exist_ok=True)
            # sqlite3's "with conn" only commits; closing() actually closes it.
            with closing(sqlite3.connect(p)) as conn, conn:
                conn.execute(SCHEMA)
                conn.execute(INDEX)

    def shard_for(self, user_id: str) -> int:
        return stable_hash(user_id) % len(self.paths)

    @contextmanager
    def connect(self, shard: int):
        conn = sqlite3.connect(self.paths[shard])
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()
