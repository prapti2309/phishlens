"""Unit tests for Email Security Analyzer (.eml)."""

import pytest

from src.email_analyzer import MAX_EML_BYTES, parse_eml_bytes


def test_parse_valid_eml_with_auth_and_mismatch():
    raw = (
        b"From: Support <support@legit-bank.com>\r\n"
        b"Reply-To: attacker@evil-domain.com\r\n"
        b"Subject: Urgent: Verify account\r\n"
        b"Authentication-Results: mx.example.com; spf=fail; dkim=pass; dmarc=none\r\n"
        b"Content-Type: text/plain; charset=utf-8\r\n\r\n"
        b"Click http://192.168.1.10/login now."
    )
    res = parse_eml_bytes(raw)
    assert res.from_address == "support@legit-bank.com"
    assert res.reply_to_mismatch is True
    assert res.spf_status == "fail"
    assert res.dkim_status == "pass"
    assert res.dmarc_status == "none"
    assert len(res.warnings) >= 2
    assert "http://192.168.1.10/login" in res.body_text


def test_parse_eml_missing_auth_reports_unknown():
    raw = b"From: alice@example.com\r\nSubject: Hello\r\n\r\nLunch today?"
    res = parse_eml_bytes(raw)
    assert res.spf_status == "unknown"
    assert res.dkim_status == "unknown"
    assert res.dmarc_status == "unknown"


def test_parse_eml_empty_or_oversized_raises():
    with pytest.raises(ValueError):
        parse_eml_bytes(b"")
    with pytest.raises(ValueError):
        parse_eml_bytes(b"x" * (MAX_EML_BYTES + 1))
