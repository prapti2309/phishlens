"""Unit tests for SQLite persistence."""

from pathlib import Path

from src.database import (
    clear_history,
    delete_analysis,
    get_analysis_by_id,
    get_history,
    init_db,
    save_analysis,
)
from src.schemas import (
    AnalysisResponse,
    ExplanationResult,
    PredictionResult,
    RiskAssessment,
)


def test_database_crud(tmp_path: Path):
    db_file = tmp_path / "test_phishlens.db"
    init_db(db_file)

    sample = AnalysisResponse(
        input_text="Congratulations! You won a prize.",
        prediction=PredictionResult("Phishing / Scam", 0.91, 0.5, "1.0.0"),
        risk=RiskAssessment(91.0, None, 91.0, "High risk", False, "No URLs"),
        urls=[],
        explanation=ExplanationResult([], [], ["Congratulations"], [], "Summary", ["Do not reply"]),
        timestamp="2026-12-17 12:00:00 UTC",
    )

    row_id = save_analysis(sample, db_path=db_file)
    assert row_id > 0

    rows = get_history(db_path=db_file)
    assert len(rows) == 1
    assert rows[0]["classification"] == "Phishing / Scam"

    fetched = get_analysis_by_id(row_id, db_path=db_file)
    assert fetched is not None
    assert fetched["original_input"] == sample.input_text

    assert delete_analysis(row_id, db_path=db_file) is True
    assert get_history(db_path=db_file) == []

    save_analysis(sample, db_path=db_file)
    removed = clear_history(db_path=db_file)
    assert removed == 1


def test_database_user_isolation_and_search(tmp_path: Path):
    db_file = tmp_path / "test_iso.db"
    sample_a = AnalysisResponse(
        input_text="User A prize scam",
        prediction=PredictionResult("Phishing / Scam", 0.90, 0.55, "2.0.0"),
        risk=RiskAssessment(90.0, None, 90.0, "High risk", False, None),
        urls=[],
        explanation=ExplanationResult([], [], [], [], "Summary", ["Action"]),
        timestamp="2026-12-17 12:00:00 UTC",
    )
    sample_b = AnalysisResponse(
        input_text="User B lunch meeting",
        prediction=PredictionResult("Legitimate", 0.05, 0.55, "2.0.0"),
        risk=RiskAssessment(5.0, None, 5.0, "Low risk", False, None),
        urls=[],
        explanation=ExplanationResult([], [], [], [], "Summary", ["Action"]),
        timestamp="2026-12-17 12:01:00 UTC",
    )

    id_a = save_analysis(sample_a, db_path=db_file, user_id="user_a")
    save_analysis(sample_b, db_path=db_file, user_id="user_b")

    rows_a = get_history(db_path=db_file, user_id="user_a")
    assert len(rows_a) == 1
    assert rows_a[0]["original_input"] == "User A prize scam"
    assert get_analysis_by_id(id_a, db_path=db_file, user_id="user_b") is None
    assert delete_analysis(id_a, db_path=db_file, user_id="user_b") is False
    assert get_analysis_by_id(id_a, db_path=db_file, user_id="user_a") is not None
    assert len(get_history(search_query="prize", db_path=db_file, user_id="user_a")) == 1
    assert len(get_history(db_path=db_file, user_id="")) == 0


def test_postgres_backend_url_normalization():
    from src.database_postgres import PostgresDatabase

    pg = PostgresDatabase("postgres://user:pass@localhost:5432/phishlens")
    assert pg.engine.url.drivername == "postgresql+psycopg"
