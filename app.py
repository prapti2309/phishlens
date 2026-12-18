"""PhishLens — Page 1: Analyse."""

from datetime import datetime, timezone

import streamlit as st

from src.auth import get_current_user, is_demo_mode
from src.config import MAX_INPUT_LENGTH, MIN_INPUT_LENGTH
from src.database import save_analysis
from src.explainability import generate_explanation
from src.predict import ModelNotLoadedError, PhishLensPredictor
from src.preprocessing import validate_input_text
from src.report_generator import generate_threat_pdf
from src.risk_scoring import calculate_risk
from src.schemas import AnalysisResponse
from src.ui_theme import (
    apply_signal_noir_theme,
    highlight_phrases_html,
    render_empty_state,
    render_metric_card,
    render_section_header,
    render_sidebar_status,
)
from src.url_inspector import inspect_urls

st.set_page_config(
    page_title="PhishLens — Analyse",
    page_icon="🛡️",
    layout="wide",
)

apply_signal_noir_theme()
render_sidebar_status("Analyse")


@st.cache_resource
def load_predictor() -> PhishLensPredictor:
    return PhishLensPredictor()


def _badge_class(risk_band: str) -> str:
    if risk_band == "High risk":
        return "sn-badge-high"
    if risk_band == "Caution":
        return "sn-badge-caution"
    return "sn-badge-low"


def _bar_color(risk_band: str) -> str:
    if risk_band == "High risk":
        return "#FF5C64"
    if risk_band == "Caution":
        return "#F4B942"
    return "#45C99A"


st.markdown(
    """
    <div style="margin-bottom: 1.25rem;">
        <div style="font-size: 0.8rem; font-weight: 600; color: #36D6E7; letter-spacing: 0.04em; text-transform: uppercase;">PhishLens</div>
        <h2 style="margin: 0.15rem 0 0.25rem 0; font-weight: 700; letter-spacing: -0.02em;">Know before you click.</h2>
        <p class="sn-muted" style="margin: 0;">Understand suspicious messages with explainable machine learning.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "message_input" not in st.session_state:
    st.session_state["message_input"] = ""


def _clear_message_input() -> None:
    st.session_state["message_input"] = ""


def _load_demo_sample(sample_text: str) -> None:
    st.session_state["message_input"] = sample_text


DEMO_SAMPLES = {
    "Bank notification": "Your A/c XX1234 is debited by INR 450.00 on 18-12-26 at Coffee Day. Avl Bal INR 12,400.",
    "Delivery notification": "Your parcel could not be delivered due to incomplete address. Pay ₹15 fee at http://tinyurl.com/pkg99",
    "OTP message": "Your one-time verification code is 482910. Do not share this OTP with anyone.",
    "Account verification": "Urgent: Verify your bank account immediately at http://192.168.1.10/login?verify=1 or it will be suspended.",
}

with st.expander("Explore demo messages (uses real ML model)", expanded=False):
    d_cols = st.columns(4)
    for idx, (label, text) in enumerate(DEMO_SAMPLES.items()):
        with d_cols[idx]:
            st.button(label, on_click=_load_demo_sample, args=(text,), use_container_width=True)


message = st.text_area(
    "Suspicious message",
    key="message_input",
    height=150,
    placeholder="Congratulations! You've won ₹50,000. Verify your bank account immediately using this link: http://bit.ly/3xExample",
    label_visibility="collapsed",
)

char_count = len(message)
st.markdown(
    f'<div class="sn-muted" style="text-align:right; font-size:0.76rem; margin-top:-0.5rem; margin-bottom:0.6rem;">{char_count:,} / {MAX_INPUT_LENGTH:,} characters</div>',
    unsafe_allow_html=True,
)

col_btn1, col_btn2, _ = st.columns([1.4, 1.1, 5.5])
with col_btn1:
    analyse_clicked = st.button("Analyse message", type="primary", use_container_width=True)
with col_btn2:
    st.button("Clear input", on_click=_clear_message_input, use_container_width=True)

st.markdown(
    '<p class="sn-muted" style="font-size:0.76rem; margin-top: 0.35rem;">Local inference only — messages are never sent to external LLM APIs, and extracted URLs are never visited or resolved.</p>',
    unsafe_allow_html=True,
)

if analyse_clicked:
    is_valid, error_msg = validate_input_text(
        message, min_length=MIN_INPUT_LENGTH, max_length=MAX_INPUT_LENGTH
    )
    if not is_valid:
        st.error(error_msg)
        st.stop()

    try:
        predictor = load_predictor()
    except ModelNotLoadedError as exc:
        st.error(f"Model unavailable: {exc}")
        st.stop()

    with st.spinner("Analysing message..."):
        prediction = predictor.predict(message)
        url_results = inspect_urls(message)
        risk = calculate_risk(prediction, url_results)
        explanation = generate_explanation(
            predictor.pipeline, message, prediction, risk, url_results
        )

    response = AnalysisResponse(
        input_text=message.strip(),
        prediction=prediction,
        risk=risk,
        urls=url_results,
        explanation=explanation,
        timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    )
    user = get_current_user()
    if not is_demo_mode():
        save_analysis(response, user_id=user.user_id if user else None)
    else:
        st.info("Demo Mode: This analysis was not saved to any personal account.")

    # A. VERDICT & THREAT SCORE
    badge_cls = _badge_class(risk.risk_band)
    bar_clr = _bar_color(risk.risk_band)
    st.markdown(
        f"""
        <div class="sn-card">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <span style="font-size:1.15rem; font-weight:600;">{prediction.label}</span>
                <span class="sn-badge {badge_cls}">{risk.risk_band} · {risk.combined_score}/100</span>
            </div>
            <div class="sn-muted" style="margin-top:0.4rem;">{explanation.summary}</div>
            <div class="sn-bar-track">
                <div class="sn-bar-fill" style="width:{min(100.0, max(0.0, risk.combined_score))}%; background-color:{bar_clr};"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # B. RISK BREAKDOWN
    m1, m2, m3 = st.columns(3)
    with m1:
        render_metric_card("Text model score", f"{risk.text_score}/100", "Weight: 70% (when URL present)")
    with m2:
        url_display = f"{risk.url_score}/100" if risk.url_score is not None else "No URL"
        render_metric_card("URL risk score", url_display, "Weight: 30% (static heuristics)")
    with m3:
        render_metric_card("Combined threat score", f"{risk.combined_score}/100", f"Band: {risk.risk_band}")

    if risk.note:
        st.caption(risk.note)

    # C. SUSPICIOUS EVIDENCE
    render_section_header("Suspicious evidence (heuristic phrase matches)")
    highlighted_html = highlight_phrases_html(message, explanation.suspicious_phrases)
    st.markdown(
        f'<div class="sn-card" style="line-height:1.6;">{highlighted_html}</div>',
        unsafe_allow_html=True,
    )

    # D. URL INSPECTION
    render_section_header("URL inspection")
    if not url_results:
        render_empty_state("No URLs were detected in this message.")
    else:
        for u in url_results:
            with st.expander(f"{u.url} — Host: {u.hostname or 'unknown'} | Risk: {u.risk_score}/100", expanded=True):
                if not u.indicators:
                    st.write("No structural URL warnings triggered.")
                else:
                    for ind in u.indicators:
                        st.markdown(f"- **{ind.name}** ({ind.severity}): {ind.description}")

    # E. WHY THIS RESULT?
    with st.expander("Why this result? (Learned ML feature contributions)", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Signals increasing threat**")
            if explanation.positive_features:
                for f in explanation.positive_features:
                    st.markdown(f"- `{f.feature}` (+{f.contribution:.3f})")
            else:
                st.write("None")
        with c2:
            st.markdown("**Signals reducing threat**")
            if explanation.negative_features:
                for f in explanation.negative_features:
                    st.markdown(f"- `{f.feature}` ({f.contribution:.3f})")
            else:
                st.write("None")

        st.caption(
            "Note: Individual words or n-grams do not prove malicious intent on their own; "
            "the Logistic Regression classifier combines all weighted features."
        )

    # F. RECOMMENDED ACTION
    render_section_header("Recommended action")
    for act in explanation.recommended_actions:
        st.markdown(f"- {act}")

    pdf_bytes = generate_threat_pdf(response, report_id=str(response.record_id or "local"))
    st.download_button(
        "Download PDF Threat Report",
        data=pdf_bytes,
        file_name="phishlens_threat_report.pdf",
        mime="application/pdf",
    )
