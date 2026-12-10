from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE = ROOT / "Backend" / "database" / "mi_panel.sqlite3"


class DatabaseManager:
    """Owns SQLite connections and the durable application-state record."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or DEFAULT_DATABASE
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS app_state (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    state_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def get_state(self) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT state_json FROM app_state WHERE id = 1"
            ).fetchone()
        return json.loads(row["state_json"]) if row else None

    def save_state(self, state: dict[str, Any]) -> None:
        encoded = json.dumps(state, ensure_ascii=False, allow_nan=False)
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO app_state (id, state_json, updated_at)
                VALUES (1, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(id) DO UPDATE SET
                    state_json = excluded.state_json,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (encoded,),
            )
