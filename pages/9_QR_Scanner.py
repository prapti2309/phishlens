"""PhishLens — QR Code Phishing Scanner."""

import streamlit as st

from src.explainability import generate_explanation
from src.predict import ModelNotLoadedError, PhishLensPredictor
from src.qr_scanner import decode_qr_bytes
from src.risk_scoring import calculate_risk
from src.ui_theme import (
    apply_signal_noir_theme,
    render_empty_state,
    render_metric_card,
    render_section_header,
    render_sidebar_status,
)
from src.url_inspector import extract_urls, inspect_urls

st.set_page_config(page_title="PhishLens — QR Scanner", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("QR Scanner")

st.markdown("## QR Code Phishing Scanner")
st.markdown('<p class="sn-muted">Upload a QR code image (PNG, JPG, JPEG, WEBP) to decode and inspect its payload safely.</p>', unsafe_allow_html=True)

uploaded = st.file_uploader("Upload QR image", type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=False)

if uploaded is not None:
    try:
        payloads = decode_qr_bytes(uploaded.getvalue())
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    if not payloads:
        render_empty_state("No QR code could be detected in this image.")
        st.stop()

    for idx, payload in enumerate(payloads, start=1):
        render_section_header(f"Decoded QR Payload #{idx}")
        st.code(payload)
        urls = extract_urls(payload)
        if not urls:
            st.info("Decoded payload is plain text (no URL detected).")
        else:
            url_results = inspect_urls(payload)
            try:
                predictor = PhishLensPredictor()
                pred = predictor.predict(payload)
                risk = calculate_risk(pred, url_results)
                expl = generate_explanation(predictor.pipeline, payload, pred, risk, url_results)
                c1, c2, c3 = st.columns(3)
                with c1:
                    render_metric_card("ML Verdict", pred.label, f"Score: {risk.text_score}/100")
                with c2:
                    render_metric_card("URL Risk", f"{risk.url_score}/100")
                with c3:
                    render_metric_card("Combined Score", f"{risk.combined_score}/100", risk.risk_band)
                for u in url_results:
                    with st.expander(f"{u.url} — Risk: {u.risk_score}/100", expanded=True):
                        for ind in u.indicators:
                            st.markdown(f"- **{ind.name}** ({ind.severity}): {ind.description}")
            except ModelNotLoadedError as exc:
                st.error(f"Model unavailable: {exc}")
