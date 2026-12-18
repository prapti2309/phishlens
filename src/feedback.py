"""User feedback & dataset governance storage for PhishLens.

Feedback is stored separately with review_status='pending' and NEVER
automatically ingested into training data.
"""

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import List, Optional

from src.config import DB_PATH

VALID_CATEGORIES = {
    "Correct detection",
    "Message is actually safe",
    "Message is actually phishing",
    "Incorrect explanation",
    "Other detection issue",
}


def init_feedback_table(db_path: Path = DB_PATH) -> None:
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                analysis_id INTEGER,
                category TEXT NOT NULL,
                explanation TEXT,
                created_at TEXT NOT NULL,
                review_status TEXT NOT NULL DEFAULT 'pending'
            )
            """
        )
        conn.commit()


def submit_feedback(
    category: str,
    explanation: str = "",
    analysis_id: Optional[int] = None,
    user_id: Optional[str] = None,
    db_path: Path = DB_PATH,
) -> int:
    if category not in VALID_CATEGORIES:
        raise ValueError(f"Invalid feedback category: {category}")
    init_feedback_table(db_path)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    with sqlite3.connect(str(db_path)) as conn:
        cur = conn.execute(
            """
            INSERT INTO feedback (user_id, analysis_id, category, explanation, created_at, review_status)
            VALUES (?, ?, ?, ?, ?, 'pending')
            """,
            (user_id, analysis_id, category, explanation.strip()[:1000], ts),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_user_feedback(user_id: Optional[str] = None, db_path: Path = DB_PATH) -> List[dict]:
    init_feedback_table(db_path)
    with sqlite3.connect(str(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        if user_id is not None:
            rows = conn.execute(
                "SELECT * FROM feedback WHERE user_id = ? ORDER BY id DESC", (user_id,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM feedback ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]
