"""Downloadable PDF Threat Investigation Report generator for PhishLens."""

from datetime import datetime, timezone
from typing import Optional

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from src.schemas import AnalysisResponse


def _safe_text(text: str) -> str:
    """Normalize text for core PDF fonts without losing readability."""
    return (
        str(text)
        .replace("₹", "INR ")
        .replace("—", "-")
        .replace("–", "-")
        .encode("latin-1", errors="replace")
        .decode("latin-1")
    )


def generate_threat_pdf(
    analysis: AnalysisResponse,
    report_id: Optional[str] = None,
    analysis_type: str = "Message Analysis",
    dataset_version: str = "2.0.0-expanded",
) -> bytes:
    """Render a structured PhishLens threat investigation PDF and return bytes."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "PhishLens - Threat Investigation Report", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 9)
    gen_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    pdf.cell(0, 6, _safe_text(f"Report ID: {report_id or 'N/A'} | Type: {analysis_type} | Generated: {gen_ts}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)

    # Verdict
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "1. Verdict & Risk Assessment", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _safe_text(f"Verdict: {analysis.prediction.label} ({analysis.risk.risk_band})"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 6, _safe_text(f"Combined Threat Score: {analysis.risk.combined_score}/100"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(
        0,
        6,
        _safe_text(
            f"ML Score: {analysis.risk.text_score}/100 | Threshold: {analysis.prediction.threshold} | "
            f"URL Score: {analysis.risk.url_score if analysis.risk.url_score is not None else 'No URL'}"
        ),
        new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )
    pdf.ln(3)

    # Submitted Content
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "2. Submitted Content", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, _safe_text(analysis.input_text[:2000]))
    pdf.ln(3)

    # URL Inspection
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "3. URL Inspection", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 9)
    if not analysis.urls:
        pdf.cell(0, 6, "No URLs detected.", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    else:
        for u in analysis.urls:
            inds = ", ".join(i.name for i in u.indicators) if u.indicators else "None"
            pdf.multi_cell(0, 5, _safe_text(f"- {u.url} (Risk: {u.risk_score}/100) | Indicators: {inds}"))
    pdf.ln(3)

    # Recommended Actions & Metadata
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "4. Recommended Actions & Model Metadata", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 9)
    for act in analysis.explanation.recommended_actions:
        pdf.multi_cell(0, 5, _safe_text(f"- {act}"))
    pdf.ln(2)
    pdf.cell(
        0,
        6,
        _safe_text(
            f"Model: v{analysis.prediction.model_version} | Dataset: {dataset_version} | "
            "Note: Heuristic bands are not a guarantee of safety."
        ),
        new_x=XPos.LMARGIN, new_y=YPos.NEXT,
    )

    return bytes(pdf.output())
