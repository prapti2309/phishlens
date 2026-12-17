"""SQLite implementation of DatabaseInterface for local development."""

from dataclasses import asdict
import json
from pathlib import Path
import sqlite3
from typing import Any, List, Optional

from src.config import DB_PATH
from src.database_interface import DatabaseInterface
from src.schemas import AnalysisResponse


class SQLiteDatabase(DatabaseInterface):
    """Local SQLite persistence backend."""

    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = Path(db_path)

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    timestamp TEXT NOT NULL,
                    original_input TEXT NOT NULL,
                    classification TEXT NOT NULL,
                    text_score REAL NOT NULL,
                    url_score REAL,
                    combined_score REAL NOT NULL,
                    explanation_json TEXT NOT NULL,
                    model_version TEXT NOT NULL
                )
                """
            )
            # Migrate existing local DBs that lack user_id
            cols = {r["name"] for r in conn.execute("PRAGMA table_info(analyses)").fetchall()}
            if "user_id" not in cols:
                conn.execute("ALTER TABLE analyses ADD COLUMN user_id TEXT")
            conn.commit()

    def save_analysis(self, analysis: AnalysisResponse, user_id: Optional[str] = None) -> int:
        self.init_db()
        payload = {
            "risk": asdict(analysis.risk),
            "urls": [asdict(u) for u in analysis.urls],
            "explanation": asdict(analysis.explanation),
        }
        explanation_json = json.dumps(payload)

        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO analyses (
                    user_id, timestamp, original_input, classification,
                    text_score, url_score, combined_score, explanation_json, model_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    analysis.timestamp,
                    analysis.input_text,
                    analysis.prediction.label,
                    analysis.risk.text_score,
                    analysis.risk.url_score,
                    analysis.risk.combined_score,
                    explanation_json,
                    analysis.prediction.model_version,
                ),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def get_history(
        self,
        classification_filter: Optional[str] = None,
        search_query: Optional[str] = None,
        limit: int = 200,
        user_id: Optional[str] = None,
    ) -> List[dict[str, Any]]:
        self.init_db()
        clauses = []
        params: list[Any] = []
        if user_id is not None:
            clauses.append("user_id = ?")
            params.append(user_id)
        if classification_filter and classification_filter != "All":
            clauses.append("classification = ?")
            params.append(classification_filter)
        if search_query and search_query.strip():
            clauses.append("LOWER(original_input) LIKE ?")
            params.append(f"%{search_query.strip().lower()}%")

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(limit)
        with self._get_connection() as conn:
            rows = conn.execute(
                f"SELECT * FROM analyses {where_sql} ORDER BY id DESC LIMIT ?",
                params,
            ).fetchall()
        return [dict(r) for r in rows]

    def get_analysis_by_id(
        self, record_id: int, user_id: Optional[str] = None
    ) -> Optional[dict[str, Any]]:
        self.init_db()
        with self._get_connection() as conn:
            if user_id is not None:
                row = conn.execute(
                    "SELECT * FROM analyses WHERE id = ? AND user_id = ?",
                    (record_id, user_id),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM analyses WHERE id = ?",
                    (record_id,),
                ).fetchone()
        return dict(row) if row else None

    def delete_analysis(self, record_id: int, user_id: Optional[str] = None) -> bool:
        self.init_db()
        with self._get_connection() as conn:
            if user_id is not None:
                cursor = conn.execute(
                    "DELETE FROM analyses WHERE id = ? AND user_id = ?",
                    (record_id, user_id),
                )
            else:
                cursor = conn.execute("DELETE FROM analyses WHERE id = ?", (record_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_history(self, user_id: Optional[str] = None) -> int:
        self.init_db()
        with self._get_connection() as conn:
            if user_id is not None:
                cursor = conn.execute("DELETE FROM analyses WHERE user_id = ?", (user_id,))
            else:
                cursor = conn.execute("DELETE FROM analyses")
            conn.commit()
            return int(cursor.rowcount)
