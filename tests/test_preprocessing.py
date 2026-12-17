"""Unit tests for text preprocessing and input validation."""

from src.preprocessing import clean_text, validate_input_text


def test_clean_text_normalizes_urls_and_whitespace():
    raw = "Click   https://evil.example.com/login?a=1   now!"
    cleaned = clean_text(raw)
    assert "__URL__" in cleaned
    assert "https://evil.example.com" not in cleaned
    assert "  " not in cleaned


def test_validate_input_text_rejects_empty_and_too_long():
    ok, _ = validate_input_text("   ")
    assert not ok

    ok, _ = validate_input_text("hi", min_length=3)
    assert not ok

    ok, _ = validate_input_text("a" * 10001, max_length=10000)
    assert not ok

    ok, err = validate_input_text("Valid message here")
    assert ok
    assert err == ""
