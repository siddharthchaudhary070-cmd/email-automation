# src/database.py
import sqlite3
from typing import Dict, List, Any
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "emails.db")

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS emails (
    id TEXT PRIMARY KEY,
    sender TEXT,
    subject TEXT,
    body TEXT,
    category TEXT,
    score REAL,
    processed_at TEXT
);
"""

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(CREATE_SQL)
    conn.commit()
    conn.close()

def save_email(record: Dict[str, Any]):
    """
    record should contain keys: id, sender, subject, body, category, score
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR REPLACE INTO emails (id, sender, subject, body, category, score, processed_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            record.get("id"),
            record.get("sender"),
            record.get("subject"),
            record.get("body"),
            record.get("category"),
            float(record.get("score") or 0.0),
            datetime.utcnow().isoformat(),
        )
    )
    conn.commit()
    conn.close()

def list_recent(limit: int = 50) -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, sender, subject, category, score, processed_at FROM emails ORDER BY processed_at DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return [
        {"id": r[0], "sender": r[1], "subject": r[2], "category": r[3], "score": r[4], "processed_at": r[5]}
        for r in rows
    ]

if __name__ == "__main__":
    init_db()
    print("DB initialized at:", DB_PATH)
