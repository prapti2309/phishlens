"""Security verification tests for PhishLens."""

from pathlib import Path

from src.database import get_history, save_analysis
from src.email_analyzer import parse_eml_bytes
from src.schemas import AnalysisResponse, ExplanationResult, PredictionResult, RiskAssessment


def test_sql_injection_in_search_query_is_parameterized(tmp_path: Path):
    db_file = tmp_path / "sqli.db"
    sample = AnalysisResponse(
        input_text="Normal message",
        prediction=PredictionResult("Legitimate", 0.05, 0.55, "2.0.0"),
        risk=RiskAssessment(5.0, None, 5.0, "Low risk", False, None),
        urls=[],
        explanation=ExplanationResult([], [], [], [], "Summary", ["Action"]),
        timestamp="2026-12-18 12:00:00 UTC",
    )
    save_analysis(sample, db_path=db_file, user_id="user_a")
    # Classic SQLi payload must be treated as literal string, returning 0 rows
    rows = get_history(search_query="' OR '1'='1", db_path=db_file, user_id="user_a")
    assert rows == []


def test_email_forged_auth_header_and_nested_mime():
    raw = (
        b"From: <spoof@example.com>\r\n"
        b"Subject: <script>alert(1)</script>\r\n"
        b"Authentication-Results: forged.local; spf=fail\r\n"
        b"Content-Type: text/plain; charset=utf-8\r\n\r\n"
        b"Body text"
    )
    res = parse_eml_bytes(raw)
    assert res.spf_status == "fail"
    assert any("SPF" in w for w in res.warnings)
