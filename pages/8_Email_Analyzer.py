"""PhishLens — Email Security Analyzer (.eml)."""

import html

import streamlit as st

from src.email_analyzer import MAX_EML_BYTES, parse_eml_bytes
from src.explainability import generate_explanation
from src.predict import ModelNotLoadedError, PhishLensPredictor
from src.risk_scoring import calculate_risk
from src.ui_theme import (
    apply_signal_noir_theme,
    render_metric_card,
    render_section_header,
    render_sidebar_status,
)
from src.url_inspector import inspect_urls

st.set_page_config(page_title="PhishLens — Email Analyzer", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("Email Analyzer")

st.markdown("## Email Security Analyzer")
st.markdown('<p class="sn-muted">Upload a <code>.eml</code> file to inspect headers, authentication results, embedded URLs, and body text.</p>', unsafe_allow_html=True)

uploaded = st.file_uploader("Upload .eml file", type=["eml"], accept_multiple_files=False)

if uploaded is not None:
    raw_bytes = uploaded.getvalue()
    if len(raw_bytes) > MAX_EML_BYTES:
        st.error(f"File exceeds {MAX_EML_BYTES // (1024 * 1024)} MB limit.")
        st.stop()

    try:
        eml = parse_eml_bytes(raw_bytes)
    except Exception as exc:
        st.error(f"Could not parse email: {exc}")
        st.stop()

    render_section_header("Email summary & authentication")
    c1, c2, c3 = st.columns(3)
    with c1:
        render_metric_card("SPF", eml.spf_status.upper())
    with c2:
        render_metric_card("DKIM", eml.dkim_status.upper())
    with c3:
        render_metric_card("DMARC", eml.dmarc_status.upper())

    st.markdown(
        f"""
        <div class="sn-card" style="margin-top:0.75rem;">
            <div><strong>Subject:</strong> {html.escape(eml.subject or '(none)')}</div>
            <div><strong>From:</strong> {html.escape(eml.from_display)} &lt;{html.escape(eml.from_address or 'missing')}&gt;</div>
            <div><strong>Reply-To:</strong> {html.escape(eml.reply_to or '(none)')}</div>
            <div><strong>Return-Path:</strong> {html.escape(eml.return_path or '(none)')}</div>
            <div class="sn-muted" style="margin-top:0.25rem;">Received hops: {eml.received_count} · Attachments: {len(eml.attachments)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if eml.warnings:
        render_section_header("Header & authentication warnings")
        for w in eml.warnings:
            st.warning(w)

    analysis_text = f"{eml.subject}\n{eml.body_text}".strip()
    if analysis_text:
        try:
            predictor = PhishLensPredictor()
            pred = predictor.predict(analysis_text)
            urls = inspect_urls(analysis_text)
            risk = calculate_risk(pred, urls)
            expl = generate_explanation(predictor.pipeline, analysis_text, pred, risk, urls)

            render_section_header("ML & URL risk assessment")
            m1, m2, m3 = st.columns(3)
            with m1:
                render_metric_card("ML Verdict", pred.label, f"Score: {risk.text_score}/100")
            with m2:
                render_metric_card("URL Risk", f"{risk.url_score}/100" if risk.url_score is not None else "No URL")
            with m3:
                render_metric_card("Combined Score", f"{risk.combined_score}/100", risk.risk_band)

            if urls:
                with st.expander(f"Embedded URLs ({len(urls)})", expanded=True):
                    for u in urls:
                        st.markdown(f"- `{u.url}` — Risk: **{u.risk_score}/100**")
            with st.expander("Recommended actions"):
                for act in expl.recommended_actions:
                    st.markdown(f"- {act}")
        except ModelNotLoadedError as exc:
            st.error(f"Model unavailable: {exc}")
