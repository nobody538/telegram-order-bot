import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "requests.db"


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                service TEXT NOT NULL,
                time TEXT NOT NULL,
                phone TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER NOT NULL
            )
            """
        )
        conn.commit()


def add_request(name: str, service: str, time: str, phone: str, user_id: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO requests (name, service, time, phone, user_id) VALUES (?, ?, ?, ?, ?)",
            (name, service, time, phone, user_id),
        )
        conn.commit()
        return cursor.lastrowid


def get_last_requests(limit: int = 10) -> list[sqlite3.Row]:
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(
            "SELECT * FROM requests ORDER BY id DESC LIMIT ?", (limit,)
        )
        return cursor.fetchall()
