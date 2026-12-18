"""PhishLens — Settings Page."""

import streamlit as st

from src.auth import enable_demo_mode, get_current_user, is_demo_mode, sign_out
from src.database import clear_history
from src.ui_theme import (
    apply_signal_noir_theme,
    get_theme_mode,
    render_section_header,
    render_sidebar_status,
    set_theme_mode,
)

st.set_page_config(page_title="PhishLens — Settings", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("Settings")

st.markdown("## Settings")

render_section_header("Appearance")
current_theme = get_theme_mode()
options = ["Dark", "Light", "System"]
selected_theme = st.radio(
    "Theme",
    options,
    index=options.index(current_theme),
    horizontal=True,
)
if selected_theme != current_theme:
    set_theme_mode(selected_theme)
    st.rerun()

render_section_header("Account")
user = get_current_user()
if user:
    st.markdown(f"**Signed in as:** {user.email}")
    if st.button("Sign out"):
        sign_out()
        st.rerun()
elif is_demo_mode():
    st.markdown("**Session:** Demo Mode (analyses are not saved)")
    if st.button("Exit Demo Mode"):
        sign_out()
        st.rerun()
else:
    st.markdown("**Session:** Local workspace")
    if st.button("Enable Demo Mode"):
        enable_demo_mode()
        st.rerun()

render_section_header("Privacy and data")
active_user_id = user.user_id if user else None
if st.button("Clear analysis history"):
    removed = clear_history(user_id=active_user_id)
    st.success(f"Removed {removed} analysis records.")

if user:
    with st.expander("Delete account"):
        st.warning("This permanently removes your personal analysis history and signs you out.")
        confirm = st.text_input("Type DELETE to confirm", key="settings_del_confirm")
        if st.button("Delete account", type="primary"):
            if confirm.strip() != "DELETE":
                st.error("Type DELETE to confirm.")
            else:
                clear_history(user_id=user.user_id)
                sign_out()
                st.info("Account data cleared and signed out.")
