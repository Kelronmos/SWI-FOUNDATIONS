"""Evidence and append-only ledger primitives."""

import hashlib
import json
import sqlite3
from pathlib import Path


def canonical_json(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def evidence_hash(value: object) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


class EvidenceLedger:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        self._connect().close()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.execute(
            "CREATE TABLE IF NOT EXISTS ledger "
            "(sequence INTEGER PRIMARY KEY AUTOINCREMENT, record_hash TEXT NOT NULL, "
            "previous_hash TEXT NOT NULL, payload TEXT NOT NULL)"
        )
        return connection

    def append(self, payload: dict) -> dict:
        encoded = canonical_json(payload)
        connection = self._connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT record_hash FROM ledger ORDER BY sequence DESC LIMIT 1"
            ).fetchone()
            previous = row[0] if row else "GENESIS"
            record_hash = hashlib.sha256(previous.encode("utf-8") + encoded).hexdigest()
            connection.execute(
                "INSERT INTO ledger(record_hash, previous_hash, payload) VALUES (?, ?, ?)",
                (record_hash, previous, encoded.decode("utf-8")),
            )
            connection.commit()
            return {"status": "APPENDED", "record_hash": record_hash, "previous_hash": previous}
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def verify(self) -> dict:
        connection = self._connect()
        try:
            rows = connection.execute(
                "SELECT sequence, record_hash, previous_hash, payload "
                "FROM ledger ORDER BY sequence"
            ).fetchall()
        finally:
            connection.close()
        previous = "GENESIS"
        for _sequence, record_hash, stored_previous, payload in rows:
            if stored_previous != previous:
                return {"status": "CHAIN_INVALID", "chain_valid": False,
                        "authorization": "NOT_ESTABLISHED"}
            expected = hashlib.sha256(
                previous.encode("utf-8") + canonical_json(json.loads(payload))
            ).hexdigest()
            if record_hash != expected:
                return {"status": "CHAIN_INVALID", "chain_valid": False,
                        "authorization": "NOT_ESTABLISHED"}
            previous = record_hash
        return {"status": "CHAIN_VALID", "chain_valid": True,
                "authorization": "NOT_ESTABLISHED", "count": len(rows)}
