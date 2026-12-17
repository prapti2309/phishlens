"""PostgreSQL (Supabase) implementation of DatabaseInterface via SQLAlchemy."""

from dataclasses import asdict
import json
from typing import Any, List, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from src.database_interface import DatabaseInterface
from src.schemas import AnalysisResponse


class PostgresDatabase(DatabaseInterface):
    """Cloud PostgreSQL persistence backend using SQLAlchemy + psycopg."""

    def __init__(self, database_url: str) -> None:
        # Normalize postgres:// to postgresql+psycopg:// for SQLAlchemy 2.x
        url = database_url
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql+psycopg://", 1)
        elif url.startswith("postgresql://") and "+psycopg" not in url:
            url = url.replace("postgresql://", "postgresql+psycopg://", 1)
        self.engine: Engine = create_engine(url, pool_pre_ping=True)

    def init_db(self) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE IF NOT EXISTS analyses (
                        id BIGSERIAL PRIMARY KEY,
                        user_id TEXT,
                        timestamp TEXT NOT NULL,
                        original_input TEXT NOT NULL,
                        classification TEXT NOT NULL,
                        text_score DOUBLE PRECISION NOT NULL,
                        url_score DOUBLE PRECISION,
                        combined_score DOUBLE PRECISION NOT NULL,
                        explanation_json TEXT NOT NULL,
                        model_version TEXT NOT NULL
                    )
                    """
                )
            )

    def save_analysis(self, analysis: AnalysisResponse, user_id: Optional[str] = None) -> int:
        payload = {
            "risk": asdict(analysis.risk),
            "urls": [asdict(u) for u in analysis.urls],
            "explanation": asdict(analysis.explanation),
        }
        explanation_json = json.dumps(payload)

        with self.engine.begin() as conn:
            row = conn.execute(
                text(
                    """
                    INSERT INTO analyses (
                        user_id, timestamp, original_input, classification,
                        text_score, url_score, combined_score, explanation_json, model_version
                    ) VALUES (
                        :user_id, :timestamp, :original_input, :classification,
                        :text_score, :url_score, :combined_score, :explanation_json, :model_version
                    ) RETURNING id
                    """
                ),
                {
                    "user_id": user_id,
                    "timestamp": analysis.timestamp,
                    "original_input": analysis.input_text,
                    "classification": analysis.prediction.label,
                    "text_score": analysis.risk.text_score,
                    "url_score": analysis.risk.url_score,
                    "combined_score": analysis.risk.combined_score,
                    "explanation_json": explanation_json,
                    "model_version": analysis.prediction.model_version,
                },
            ).fetchone()
            return int(row[0])

    def get_history(
        self,
        classification_filter: Optional[str] = None,
        search_query: Optional[str] = None,
        limit: int = 200,
        user_id: Optional[str] = None,
    ) -> List[dict[str, Any]]:
        clauses = []
        params: dict[str, Any] = {"limit": limit}
        if user_id is not None:
            clauses.append("user_id = :user_id")
            params["user_id"] = user_id
        if classification_filter and classification_filter != "All":
            clauses.append("classification = :classification")
            params["classification"] = classification_filter
        if search_query and search_query.strip():
            clauses.append("LOWER(original_input) LIKE :search_q")
            params["search_q"] = f"%{search_query.strip().lower()}%"

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        with self.engine.connect() as conn:
            rows = conn.execute(
                text(f"SELECT * FROM analyses {where_sql} ORDER BY id DESC LIMIT :limit"),
                params,
            ).mappings().all()
        return [dict(r) for r in rows]

    def get_analysis_by_id(
        self, record_id: int, user_id: Optional[str] = None
    ) -> Optional[dict[str, Any]]:
        with self.engine.connect() as conn:
            if user_id is not None:
                row = conn.execute(
                    text("SELECT * FROM analyses WHERE id = :id AND user_id = :user_id"),
                    {"id": record_id, "user_id": user_id},
                ).mappings().fetchone()
            else:
                row = conn.execute(
                    text("SELECT * FROM analyses WHERE id = :id"),
                    {"id": record_id},
                ).mappings().fetchone()
        return dict(row) if row else None

    def delete_analysis(self, record_id: int, user_id: Optional[str] = None) -> bool:
        with self.engine.begin() as conn:
            if user_id is not None:
                res = conn.execute(
                    text("DELETE FROM analyses WHERE id = :id AND user_id = :user_id"),
                    {"id": record_id, "user_id": user_id},
                )
            else:
                res = conn.execute(
                    text("DELETE FROM analyses WHERE id = :id"),
                    {"id": record_id},
                )
            return res.rowcount > 0

    def clear_history(self, user_id: Optional[str] = None) -> int:
        with self.engine.begin() as conn:
            if user_id is not None:
                res = conn.execute(
                    text("DELETE FROM analyses WHERE user_id = :user_id"),
                    {"user_id": user_id},
                )
            else:
                res = conn.execute(text("DELETE FROM analyses"))
            return int(res.rowcount)
