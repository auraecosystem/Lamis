"""Persistent, bounded conversation memory for LAMIS.

This module stores text-only conversation turns in SQLite. It deliberately does
not persist camera frames, audio payloads, credentials, or actuator commands.
"""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any

_ALLOWED_ROLES = {"system", "user", "assistant"}
_MAX_MESSAGE_CHARS = 32_000


class SQLiteMemoryStore:
    """Small durable conversation store with bounded context retrieval."""

    def __init__(self, database_path: str | os.PathLike[str]) -> None:
        raw_path = os.fspath(database_path)
        if raw_path == ":memory:":
            raise ValueError("Use a file-backed database for persistent memory")
        self.database_path = Path(raw_path).expanduser()
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.database_path,
            timeout=5.0,
            isolation_level=None,
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        return connection

    @contextmanager
    def _connection(self):
        connection = self._connect()
        try:
            yield connection
            if connection.in_transaction:
                connection.commit()
        except Exception:
            if connection.in_transaction:
                connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connection() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL REFERENCES conversations(session_id)
                        ON DELETE CASCADE,
                    role TEXT NOT NULL CHECK (role IN ('system', 'user', 'assistant')),
                    content TEXT NOT NULL,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE INDEX IF NOT EXISTS idx_messages_session_id
                    ON messages(session_id, id);
                """
            )
        try:
            os.chmod(self.database_path, 0o600)
        except OSError:
            # Some filesystems do not implement POSIX permission bits.
            pass

    def append(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> int:
        if not isinstance(session_id, str) or not session_id.strip():
            raise ValueError("session_id must be a non-empty string")
        if role not in _ALLOWED_ROLES:
            raise ValueError(f"role must be one of {sorted(_ALLOWED_ROLES)}")
        if not isinstance(content, str):
            raise TypeError("content must be a string")
        if len(content) > _MAX_MESSAGE_CHARS:
            raise ValueError(f"content exceeds {_MAX_MESSAGE_CHARS} characters")
        metadata_json = json.dumps(metadata or {}, ensure_ascii=False)

        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                """
                INSERT INTO conversations(session_id)
                VALUES (?)
                ON CONFLICT(session_id) DO UPDATE
                SET updated_at = CURRENT_TIMESTAMP
                """,
                (session_id,),
            )
            cursor = connection.execute(
                """
                INSERT INTO messages(session_id, role, content, metadata_json)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, role, content, metadata_json),
            )
            return int(cursor.lastrowid)

    def get_context(
        self,
        session_id: str,
        limit: int = 12,
    ) -> list[dict[str, Any]]:
        if not isinstance(limit, int) or limit < 1 or limit > 500:
            raise ValueError("limit must be an integer between 1 and 500")
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT role, content, metadata_json, created_at
                FROM (
                    SELECT id, role, content, metadata_json, created_at
                    FROM messages
                    WHERE session_id = ?
                    ORDER BY id DESC
                    LIMIT ?
                )
                ORDER BY id ASC
                """,
                (session_id, limit),
            ).fetchall()

        return [
            {
                "role": row["role"],
                "content": row["content"],
                "metadata": json.loads(row["metadata_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def clear(self, session_id: str) -> None:
        """Delete all stored turns for one session."""
        with self._connection() as connection:
            connection.execute(
                "DELETE FROM conversations WHERE session_id = ?",
                (session_id,),
            )
