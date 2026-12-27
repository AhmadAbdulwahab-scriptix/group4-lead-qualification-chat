"""Saves chats and finished leads in a local SQLite file, so a chat can continue."""
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages (conversation_id, id);
CREATE TABLE IF NOT EXISTS leads (
    conversation_id TEXT PRIMARY KEY,
    summary TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class ChatStore:
    def __init__(self, path: str):
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript(SCHEMA)

    @contextmanager
    def _connect(self):
        """One short-lived connection per operation: safe across FastAPI's threads."""
        db = sqlite3.connect(self._path)
        try:
            with db:  # commits on success, rolls back on error
                yield db
        finally:
            db.close()

    def get_history(self, conversation_id: str) -> list[dict]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
                (conversation_id,)).fetchall()
        return [{"role": role, "content": content} for role, content in rows]

    def save_turn(self, conversation_id: str, user_text: str, reply: str,
                  summary: dict | None = None) -> None:
        """Save the message, the reply and any finished lead together."""
        with self._connect() as db:
            db.executemany(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
                [(conversation_id, "user", user_text), (conversation_id, "assistant", reply)])
            if summary is not None:
                db.execute(
                    "INSERT OR REPLACE INTO leads (conversation_id, summary) VALUES (?, ?)",
                    (conversation_id, json.dumps(summary)))

    def get_lead(self, conversation_id: str) -> dict | None:
        with self._connect() as db:
            row = db.execute("SELECT summary FROM leads WHERE conversation_id = ?",
                             (conversation_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def list_leads(self) -> list[dict]:
        with self._connect() as db:
            rows = db.execute("SELECT conversation_id, summary, created_at FROM leads "
                              "ORDER BY created_at DESC").fetchall()
        return [{"conversation_id": cid, "created_at": created, **json.loads(summary)}
                for cid, summary, created in rows]
