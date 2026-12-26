"""Small persistent queue. Use one Queue per worker thread."""
import sqlite3
import time
import uuid
import math

class Queue:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS wayqueue (
            id TEXT PRIMARY KEY, body TEXT NOT NULL, due REAL NOT NULL,
            token TEXT, attempts INTEGER DEFAULT 0, done INTEGER DEFAULT 0)""")

        self.db.execute("CREATE INDEX IF NOT EXISTS wayqueue_due ON wayqueue(done,due,id)")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def close(self):
        self.db.close()

    def add(self, key, body, due):
        """Return False if key has already been scheduled, even if completed."""
        if not isinstance(key, str) or not key or not math.isfinite(due):
            raise ValueError("expected a nonempty string key and finite timestamp")
        with self.db:
            return self.db.execute(
                "INSERT INTO wayqueue(id,body,due) VALUES(?,?,?) ON CONFLICT(id) DO NOTHING",
                (key, body, due)).rowcount == 1

    def claim(self, lease=60, *, now=None):
        if not math.isfinite(lease) or lease <= 0:
            raise ValueError("lease must be positive")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if now is None:
                now = time.time()
            deadline = now + lease
            if not math.isfinite(deadline) or deadline <= now:
                raise ValueError("lease must produce a finite deadline later than now")
            row = self.db.execute("""SELECT id,body,attempts FROM wayqueue
                WHERE done=0 AND due<=? ORDER BY due,id LIMIT 1""", (now,)).fetchone()
            if row is None:
                return None
            token = uuid.uuid4().hex
            self.db.execute("""UPDATE wayqueue SET token=?,due=?,attempts=attempts+1
                WHERE id=?""", (token, deadline, row["id"]))
            return dict(row, token=token, attempts=row["attempts"]+1)

    def finish(self, job, *, retry_at=None):
        """A stale worker cannot finish a job reclaimed by someone else."""
        if retry_at is not None and not math.isfinite(retry_at):
            raise ValueError("retry_at must be finite")
        with self.db:
            return self.db.execute("""UPDATE wayqueue SET done=?,due=?,token=NULL
                WHERE id=? AND token=?""",
                (retry_at is None, retry_at or 0, job["id"], job["token"])).rowcount == 1


