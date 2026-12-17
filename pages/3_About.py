"""PhishLens — Page 4: About."""

import streamlit as st

from src.ui_theme import apply_signal_noir_theme, render_section_header, render_sidebar_status

st.set_page_config(page_title="PhishLens — About", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("About")

st.markdown(
    """
    <div style="margin-bottom: 1.25rem;">
        <h2 style="margin: 0 0 0.25rem 0; font-weight: 700; letter-spacing: -0.02em;">About PhishLens</h2>
        <p class="sn-muted" style="margin: 0;">Local, explainable AI-powered phishing and scam detection.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

render_section_header("Overview")
st.markdown(
    '<div class="sn-card">PhishLens analyses suspicious messages locally using a supervised machine learning classifier and static URL heuristics—without sending user data to external LLM APIs.</div>',
    unsafe_allow_html=True,
)

render_section_header("How the ML model works")
st.markdown(
    '<div class="sn-card">A Scikit-learn Pipeline combines word n-gram (1–2) and character n-gram (3–5) TF-IDF features with Logistic Regression. Explanations are computed directly from per-message TF-IDF values multiplied by learned model coefficients.</div>',
    unsafe_allow_html=True,
)

render_section_header("URL inspection")
st.markdown(
    '<div class="sn-card">Extracted URLs are inspected statically for IP hostnames, Punycode, link shorteners, deep subdomains, excessive length, embedded @ symbols, and suspicious query parameters. PhishLens never opens, visits, or resolves submitted URLs.</div>',
    unsafe_allow_html=True,
)

render_section_header("Dataset provenance")
st.markdown(
    '<div class="sn-card">Trained on 73,078 deduplicated messages combining the UCI SMS Spam Collection v.1 (CC BY 4.0) and the public Smishing_Dataset.</div>',
    unsafe_allow_html=True,
)

render_section_header("Limitations and privacy")
st.markdown(
    '<div class="sn-card">Risk bands (0–29 Low risk, 30–59 Caution, 60–100 High risk) are application-defined heuristics and never a guarantee of safety. All inference and SQLite history storage happen locally on your machine.</div>',
    unsafe_allow_html=True,
)
