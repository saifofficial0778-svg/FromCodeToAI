"""Atomic rolling daily quota shared by workers on the same filesystem."""

import math
import sqlite3
import time
from contextlib import closing
from pathlib import Path

DATABASE = Path(__file__).resolve().parents[2] / ".chat-quota.sqlite3"
LIMIT = 20
WINDOW = 24 * 60 * 60


def check_rate_limit(client_id: str) -> tuple[bool, int]:
    with closing(sqlite3.connect(DATABASE, timeout=5)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS hits (ip TEXT NOT NULL, ts REAL NOT NULL)")
        db.execute("CREATE INDEX IF NOT EXISTS hits_ip_time ON hits(ip, ts)")
        db.execute("CREATE INDEX IF NOT EXISTS hits_time ON hits(ts)")
        now = time.time()
        db.execute("DELETE FROM hits WHERE ts <= ?", (now - WINDOW,))
        count, oldest = db.execute(
            "SELECT count(*), min(ts) FROM hits WHERE ip = ?", (client_id,)
        ).fetchone()
        if count >= LIMIT:
            return False, max(1, math.ceil(oldest + WINDOW - now))
        db.execute("INSERT INTO hits VALUES (?, ?)", (client_id, now))
        return True, 0
