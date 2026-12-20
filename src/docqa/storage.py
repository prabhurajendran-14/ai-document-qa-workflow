"""SQLite storage. One file, no server: right for a single-user tool and a demo.

Phase 7 stores runs. Phase 8 adds findings and review decisions.
Key fields get their own columns so they can be queried and charted; the full
run log is also kept as JSON in the `data` column, so nothing is lost.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from docqa.models import RunLog

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    run_id          TEXT PRIMARY KEY,
    timestamp       TEXT NOT NULL,
    document        TEXT NOT NULL,
    status          TEXT NOT NULL,
    partial         INTEGER NOT NULL,
    model           TEXT,
    reported        INTEGER NOT NULL,
    queued          INTEGER NOT NULL,
    blocked         INTEGER NOT NULL,
    dismissed       INTEGER NOT NULL,
    errors          INTEGER NOT NULL,
    input_tokens    INTEGER NOT NULL,
    output_tokens   INTEGER NOT NULL,
    cost_usd        REAL NOT NULL,
    latency_seconds REAL NOT NULL,
    data            TEXT NOT NULL
);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # rows behave like dicts: row["status"]
    conn.executescript(SCHEMA)
    return conn


def save_run(conn: sqlite3.Connection, log: RunLog) -> None:
    conn.execute(
        """INSERT INTO runs (run_id, timestamp, document, status, partial, model, reported, queued,
                             blocked, dismissed, errors, input_tokens, output_tokens, cost_usd,
                             latency_seconds, data)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (log.run_id, log.timestamp, log.document, log.status, int(log.partial), log.model,
         log.totals.reported, log.totals.queued, log.totals.blocked, log.totals.dismissed,
         len(log.errors), log.totals.input_tokens, log.totals.output_tokens, log.totals.cost_usd,
         log.latency_seconds, log.model_dump_json()),
    )
    conn.commit()


def get_run(conn: sqlite3.Connection, run_id: str) -> RunLog | None:
    row = conn.execute("SELECT data FROM runs WHERE run_id = ?", (run_id,)).fetchone()
    return RunLog.model_validate(json.loads(row["data"])) if row else None


def list_runs(conn: sqlite3.Connection, limit: int = 100) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT * FROM runs ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()
