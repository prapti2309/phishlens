"""Unit tests for QR Scanner and PDF Threat Report Generator."""

import io

from PIL import Image
import pytest

from src.qr_scanner import MAX_QR_BYTES, decode_qr_bytes
from src.report_generator import generate_threat_pdf
from src.schemas import (
    AnalysisResponse,
    ExplanationResult,
    PredictionResult,
    RiskAssessment,
    URLIndicator,
    URLInspectionResult,
)


def test_qr_scanner_rejects_empty_invalid_and_oversized():
    with pytest.raises(ValueError):
        decode_qr_bytes(b"")
    with pytest.raises(ValueError):
        decode_qr_bytes(b"not-an-image")
    with pytest.raises(ValueError):
        decode_qr_bytes(b"x" * (MAX_QR_BYTES + 1))


def test_qr_scanner_blank_png_returns_empty_list():
    buf = io.BytesIO()
    Image.new("RGB", (100, 100), color=(255, 255, 255)).save(buf, format="PNG")
    assert decode_qr_bytes(buf.getvalue()) == []


def test_generate_threat_pdf_with_unicode_and_urls():
    analysis = AnalysisResponse(
        input_text="Congratulations! You won ₹50,000 at http://bit.ly/3xWin",
        prediction=PredictionResult("Phishing / Scam", 0.95, 0.55, "2.0.0"),
        risk=RiskAssessment(95.0, 40.0, 78.5, "High risk", True, None),
        urls=[
            URLInspectionResult(
                url="http://bit.ly/3xWin",
                hostname="bit.ly",
                scheme="http",
                risk_score=40.0,
                indicators=[URLIndicator("URL Shortener", "Shortened link", "moderate", 30.0)],
            )
        ],
        explanation=ExplanationResult([], [], ["Congratulations"], [], "High risk", ["Do not click."]),
        timestamp="2026-12-18 12:00:00 UTC",
    )
    pdf_bytes = generate_threat_pdf(analysis, report_id="42")
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 500
