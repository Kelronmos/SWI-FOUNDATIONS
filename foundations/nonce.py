"""Persistent, atomic SQLite nonce consumption."""

import sqlite3
from pathlib import Path
from typing import Mapping


class PersistentNonceStore:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        connection = sqlite3.connect(self.db_path)
        connection.execute(
            "CREATE TABLE IF NOT EXISTS consumed_nonces "
            "(nonce TEXT PRIMARY KEY, workflow_id TEXT NOT NULL, "
            "scope TEXT NOT NULL, record_hash TEXT NOT NULL, consumed_at TEXT NOT NULL)"
        )
        connection.commit()
        connection.close()

    def consume(self, nonce: str, workflow_id: str, scope: str,
                record_hash: str, consumed_at: str) -> dict:
        connection = sqlite3.connect(self.db_path)
        try:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute(
                "SELECT nonce, workflow_id, scope, record_hash FROM consumed_nonces "
                "WHERE nonce = ?", (nonce,)
            ).fetchone()
            if existing:
                return {"status": "REPLAY_REJECTED", "authorization": "NOT_ESTABLISHED",
                        "execution": "NOT_PERFORMED"}
            connection.execute(
                "INSERT INTO consumed_nonces "
                "(nonce, workflow_id, scope, record_hash, consumed_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (nonce, workflow_id, scope, record_hash, consumed_at),
            )
            connection.commit()
            return {"status": "NONCE_CONSUMED", "authorization": "NOT_ESTABLISHED",
                    "execution": "NOT_PERFORMED"}
        except sqlite3.IntegrityError:
            connection.rollback()
            return {"status": "REPLAY_REJECTED", "authorization": "NOT_ESTABLISHED",
                    "execution": "NOT_PERFORMED"}
        finally:
            connection.close()
