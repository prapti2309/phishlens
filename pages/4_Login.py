"""PhishLens — Login Page."""

import streamlit as st

from src.auth import (
    enable_demo_mode,
    get_current_user,
    send_password_reset,
    sign_in_with_password,
)
from src.ui_theme import apply_signal_noir_theme, render_sidebar_status

st.set_page_config(page_title="PhishLens — Login", page_icon="🛡️", layout="centered")
apply_signal_noir_theme()
render_sidebar_status("Login")

if get_current_user():
    st.success("You are already signed in.")
    st.page_link("app.py", label="Go to Analyse", icon=":material/shield:")
    st.stop()

st.markdown(
    """
    <div style="margin-bottom: 1.25rem;">
        <div style="font-size: 0.8rem; font-weight: 600; color: #36D6E7; letter-spacing: 0.04em; text-transform: uppercase;">PhishLens</div>
        <h2 style="margin: 0.15rem 0 0.25rem 0; font-weight: 700;">Sign in to your workspace</h2>
        <p class="sn-muted" style="margin: 0;">Access your private analysis history and threat reports.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

email = st.text_input("Email address", placeholder="you@example.com")
show_pw = st.checkbox("Show password", value=False)
password = st.text_input("Password", type="default" if show_pw else "password")

col1, col2 = st.columns(2)
with col1:
    if st.button("Sign in", type="primary", use_container_width=True):
        if not email.strip() or not password:
            st.error("Please enter both email and password.")
        else:
            with st.spinner("Signing in..."):
                ok, msg = sign_in_with_password(email, password)
            if ok:
                st.success(msg)
                st.switch_page("app.py")
            else:
                st.error(msg)
with col2:
    if st.button("Explore Demo", use_container_width=True):
        enable_demo_mode()
        st.switch_page("app.py")

with st.expander("Forgot password?"):
    reset_email = st.text_input("Recovery email", placeholder="you@example.com", key="reset_email")
    if st.button("Send reset link"):
        if not reset_email.strip():
            st.error("Please enter your email address.")
        else:
            ok, msg = send_password_reset(reset_email)
            if ok:
                st.info(msg)
            else:
                st.error(msg)

st.markdown("---")
st.page_link("pages/5_Signup.py", label="Don't have an account? Create one", icon=":material/person_add:")
