"""PhishLens — Sign Up Page."""

import streamlit as st

from src.auth import sign_up_with_password
from src.ui_theme import apply_signal_noir_theme, render_sidebar_status

st.set_page_config(page_title="PhishLens — Sign Up", page_icon="🛡️", layout="centered")
apply_signal_noir_theme()
render_sidebar_status("Sign up")

st.markdown(
    """
    <div style="margin-bottom: 1.25rem;">
        <div style="font-size: 0.8rem; font-weight: 600; color: #36D6E7; letter-spacing: 0.04em; text-transform: uppercase;">PhishLens</div>
        <h2 style="margin: 0.15rem 0 0.25rem 0; font-weight: 700;">Create your account</h2>
        <p class="sn-muted" style="margin: 0;">Save and manage your personal phishing analysis history.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

email = st.text_input("Email address", placeholder="you@example.com")
password = st.text_input("Password", type="password", help="Minimum 8 characters.")
confirm_password = st.text_input("Confirm password", type="password")

if st.button("Create account", type="primary", use_container_width=True):
    if not email.strip() or "@" not in email:
        st.error("Please enter a valid email address.")
    elif len(password) < 8:
        st.error("Password must be at least 8 characters long.")
    elif password != confirm_password:
        st.error("Passwords do not match.")
    else:
        with st.spinner("Creating account..."):
            ok, msg = sign_up_with_password(email, password)
        if ok:
            st.success(msg)
        else:
            st.error(msg)

st.markdown("---")
st.page_link("pages/4_Login.py", label="Already have an account? Sign in", icon=":material/login:")
