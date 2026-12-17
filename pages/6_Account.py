"""PhishLens — Account Page."""

import streamlit as st

from src.auth import get_current_user, sign_out, update_password
from src.database import clear_history
from src.ui_theme import apply_signal_noir_theme, render_section_header, render_sidebar_status

st.set_page_config(page_title="PhishLens — Account", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("Account")

user = get_current_user()
if not user:
    st.warning("Please sign in to view your account.")
    st.page_link("pages/4_Login.py", label="Go to Login", icon=":material/login:")
    st.stop()

st.markdown("## Account")

render_section_header("Profile")
st.markdown(
    f"""
    <div class="sn-card">
        <div><strong>Email:</strong> {user.email}</div>
        <div class="sn-muted" style="margin-top:0.25rem;">Account created: {user.created_at or 'Verified session'}</div>
    </div>
    """,
    unsafe_allow_html=True,
)
with st.expander("Technical details"):
    st.code(f"User ID: {user.user_id}")

render_section_header("Security")
new_pw = st.text_input("New password", type="password", key="acct_new_pw")
if st.button("Update password"):
    if len(new_pw) < 8:
        st.error("Password must be at least 8 characters.")
    else:
        ok, msg = update_password(new_pw)
        if ok:
            st.success(msg)
        else:
            st.error(msg)

if st.button("Sign out"):
    sign_out()
    st.rerun()

render_section_header("Privacy")
if st.button("Clear my analysis history"):
    removed = clear_history(user_id=user.user_id)
    st.success(f"Removed {removed} analysis records.")

with st.expander("Delete account"):
    st.warning("Deleting your account permanently removes your personal analysis history.")
    confirm_del = st.text_input("Type DELETE to confirm", key="confirm_acct_del")
    if st.button("Delete my account", type="primary"):
        if confirm_del.strip() != "DELETE":
            st.error("Please type DELETE to confirm.")
        else:
            clear_history(user_id=user.user_id)
            sign_out()
            st.info("Your local analysis records have been removed and you have been signed out.")
