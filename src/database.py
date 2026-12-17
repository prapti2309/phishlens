"""Environment-aware database facade for PhishLens (SQLite local / PostgreSQL cloud)."""

import os
from pathlib import Path
from typing import Any, List, Optional

from src.config import DB_PATH
from src.database_interface import DatabaseInterface
from src.database_sqlite import SQLiteDatabase
from src.schemas import AnalysisResponse


def _resolve_database_url() -> Optional[str]:
    """Check environment variable or Streamlit secrets for DATABASE_URL."""
    env_url = os.environ.get("DATABASE_URL")
    if env_url:
        return env_url
    try:
        import streamlit as st

        if "DATABASE_URL" in st.secrets:
            return str(st.secrets["DATABASE_URL"])
    except Exception:
        pass
    return None


def get_database_backend(db_path: Path = DB_PATH) -> DatabaseInterface:
    """Return PostgresDatabase when DATABASE_URL is configured, else SQLiteDatabase."""
    if db_path == DB_PATH:
        db_url = _resolve_database_url()
        if db_url:
            from src.database_postgres import PostgresDatabase

            return PostgresDatabase(db_url)
    return SQLiteDatabase(db_path)


def init_db(db_path: Path = DB_PATH) -> None:
    get_database_backend(db_path).init_db()


def save_analysis(
    analysis: AnalysisResponse, db_path: Path = DB_PATH, user_id: Optional[str] = None
) -> int:
    return get_database_backend(db_path).save_analysis(analysis, user_id=user_id)


def get_history(
    classification_filter: Optional[str] = None,
    search_query: Optional[str] = None,
    limit: int = 200,
    db_path: Path = DB_PATH,
    user_id: Optional[str] = None,
) -> List[dict[str, Any]]:
    return get_database_backend(db_path).get_history(
        classification_filter=classification_filter,
        search_query=search_query,
        limit=limit,
        user_id=user_id,
    )


def get_analysis_by_id(
    record_id: int, db_path: Path = DB_PATH, user_id: Optional[str] = None
) -> Optional[dict[str, Any]]:
    return get_database_backend(db_path).get_analysis_by_id(record_id, user_id=user_id)


def delete_analysis(
    record_id: int, db_path: Path = DB_PATH, user_id: Optional[str] = None
) -> bool:
    return get_database_backend(db_path).delete_analysis(record_id, user_id=user_id)


def clear_history(db_path: Path = DB_PATH, user_id: Optional[str] = None) -> int:
    return get_database_backend(db_path).clear_history(user_id=user_id)
