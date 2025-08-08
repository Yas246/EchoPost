from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

from config import get_settings

SETTINGS = get_settings()


def _connect() -> sqlite3.Connection:
    connection = sqlite3.connect(str(SETTINGS.database_path))
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    SETTINGS.database_path.parent.mkdir(parents=True, exist_ok=True)
    with _connect() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                platform TEXT NOT NULL,
                content TEXT NOT NULL,
                status TEXT NOT NULL,
                url TEXT
            )
            """
        )
        connection.commit()


def log_post(platform: str, content: str, status: str, url: Optional[str]) -> None:
    created_at = datetime.utcnow().isoformat()
    with _connect() as connection:
        connection.execute(
            "INSERT INTO posts (created_at, platform, content, status, url) VALUES (?, ?, ?, ?, ?)",
            (created_at, platform, content, status, url),
        )
        connection.commit()


def list_recent(limit: int = 50) -> Iterable[sqlite3.Row]:
    with _connect() as connection:
        cursor = connection.execute(
            "SELECT * FROM posts ORDER BY id DESC LIMIT ?", (limit,)
        )
        yield from cursor.fetchall() 