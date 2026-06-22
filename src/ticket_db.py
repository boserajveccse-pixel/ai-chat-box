import sqlite3
from pathlib import Path
from typing import List, Dict

DB_PATH = Path("data/tickets.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def _connect():
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def save_ticket(question: str, answer: str) -> None:
    with _connect() as conn:
        conn.execute(
            "INSERT INTO tickets (question, answer) VALUES (?, ?)",
            (question, answer),
        )
        conn.commit()


def get_all_tickets() -> List[Dict]:
    with _connect() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, question, answer, created_at FROM tickets ORDER BY id DESC LIMIT 20"
        ).fetchall()
        return [dict(row) for row in rows]
