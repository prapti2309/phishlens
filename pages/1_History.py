"""PhishLens — Page 2: History."""

import html
import json

import pandas as pd
import streamlit as st

from src.auth import get_current_user, is_auth_configured
from src.database import (
    clear_history,
    delete_analysis,
    get_analysis_by_id,
    get_history,
)
from src.ui_theme import (
    apply_signal_noir_theme,
    render_empty_state,
    render_section_header,
    render_sidebar_status,
)

st.set_page_config(page_title="PhishLens — History", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("History")

user = get_current_user()
if is_auth_configured() and not user:
    st.warning("Please sign in to access your private analysis history.")
    st.page_link("pages/4_Login.py", label="Go to Login", icon=":material/login:")
    st.stop()
active_user_id = user.user_id if user else None

st.markdown(
    """
    <div style="margin-bottom: 1.25rem;">
        <h2 style="margin: 0 0 0.25rem 0; font-weight: 700; letter-spacing: -0.02em;">Analysis History</h2>
        <p class="sn-muted" style="margin: 0;">Review, search, or remove previously analysed messages stored locally in SQLite.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_search, col_filter, col_clear = st.columns([2.2, 1.5, 1.2])
with col_search:
    search_query = st.text_input("Search messages", placeholder="Search message text...")
with col_filter:
    cls_filter = st.selectbox(
        "Filter by classification",
        ["All", "Phishing / Scam", "Legitimate"],
    )
with col_clear:
    st.write("")
    if "confirm_clear" not in st.session_state:
        st.session_state["confirm_clear"] = False
    if not st.session_state["confirm_clear"]:
        if st.button("Clear all history", use_container_width=True):
            st.session_state["confirm_clear"] = True
            st.rerun()
    else:
        c_yes, c_no = st.columns(2)
        with c_yes:
            if st.button("Confirm", type="primary", use_container_width=True):
                clear_history(user_id=active_user_id)
                st.session_state["confirm_clear"] = False
                st.rerun()
        with c_no:
            if st.button("Cancel", use_container_width=True):
                st.session_state["confirm_clear"] = False
                st.rerun()

rows = get_history(classification_filter=cls_filter, user_id=active_user_id)
if search_query.strip():
    q = search_query.strip().lower()
    rows = [r for r in rows if q in r["original_input"].lower()]

if not rows:
    render_empty_state("No saved analyses match your current filter.")
    st.stop()

table_data = [
    {
        "ID": r["id"],
        "Date (UTC)": r["timestamp"],
        "Message preview": (r["original_input"][:75] + "…") if len(r["original_input"]) > 75 else r["original_input"],
        "Verdict": r["classification"],
        "Threat score": f"{r['combined_score']:.1f}/100",
    }
    for r in rows
]
st.dataframe(
    pd.DataFrame(table_data),
    use_container_width=True,
    hide_index=True,
    column_config={
        "Threat score": st.column_config.TextColumn("Threat score", help="Combined 0-100 risk score"),
    },
)

render_section_header("Analysis detail")
col_sel, col_del = st.columns([3, 1])
with col_sel:
    selected_id = st.selectbox("Select record ID", [r["id"] for r in rows], label_visibility="collapsed")
with col_del:
    if st.button("Delete record", use_container_width=True):
        delete_analysis(int(selected_id), user_id=active_user_id)
        st.rerun()

record = get_analysis_by_id(int(selected_id), user_id=active_user_id)
if record:
    details = json.loads(record["explanation_json"])
    url_score_str = f"{record['url_score']}/100" if record["url_score"] is not None else "No URL"
    st.markdown(
        f"""
        <div class="sn-card">
            <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.5rem;">
                <strong>{record['classification']}</strong>
                <span class="sn-muted">Score: {record['combined_score']}/100 · Text: {record['text_score']}/100 · URL: {url_score_str} · Model v{record['model_version']}</span>
            </div>
            <hr style="border-color:#27313B; margin:0.65rem 0;">
            <div style="white-space:pre-wrap; line-height:1.55;">{html.escape(record['original_input'])}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.expander("Advanced technical details"):
        st.json(details)
