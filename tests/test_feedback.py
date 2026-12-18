"""Unit tests for User Feedback & Threat Analytics."""

from pathlib import Path

import pytest

from src.feedback import get_user_feedback, submit_feedback


def test_feedback_submission_and_user_isolation(tmp_path: Path):
    db_file = tmp_path / "fb.db"
    fid = submit_feedback(
        category="Message is actually safe",
        explanation="Legit bank alert",
        analysis_id=10,
        user_id="user_a",
        db_path=db_file,
    )
    assert fid > 0
    rows_a = get_user_feedback(user_id="user_a", db_path=db_file)
    rows_b = get_user_feedback(user_id="user_b", db_path=db_file)
    assert len(rows_a) == 1
    assert rows_a[0]["review_status"] == "pending"
    assert len(rows_b) == 0


def test_feedback_rejects_invalid_category(tmp_path: Path):
    with pytest.raises(ValueError):
        submit_feedback(category="Invalid Category", db_path=tmp_path / "fb.db")
