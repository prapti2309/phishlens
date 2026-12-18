"""PhishLens — Personal Threat Analytics."""

import json

import pandas as pd
import plotly.express as px
import streamlit as st

from src.auth import get_current_user, is_auth_configured
from src.database import get_history
from src.ui_theme import (
    apply_signal_noir_theme,
    get_theme_mode,
    render_empty_state,
    render_metric_card,
    render_section_header,
    render_sidebar_status,
)

st.set_page_config(page_title="PhishLens — Threat Analytics", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("Threat Analytics")

user = get_current_user()
if is_auth_configured() and not user:
    st.warning("Please sign in to view your personal threat analytics.")
    st.page_link("pages/4_Login.py", label="Go to Login", icon=":material/login:")
    st.stop()

active_user_id = user.user_id if user else None
st.markdown("## Threat Analytics")
st.markdown('<p class="sn-muted">Personal analysis trends scoped strictly to your account.</p>', unsafe_allow_html=True)

rows = get_history(limit=500, user_id=active_user_id)
if not rows:
    render_empty_state("No analyses recorded yet. Run an analysis to see your personal threat trends.")
    st.stop()

df = pd.DataFrame(rows)
total = len(df)
safe_cnt = int((df["combined_score"] <= 29).sum())
caution_cnt = int(((df["combined_score"] > 29) & (df["combined_score"] <= 59)).sum())
high_cnt = int((df["combined_score"] > 59).sum())

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_metric_card("Total analyses", str(total))
with c2:
    render_metric_card("Low risk", str(safe_cnt))
with c3:
    render_metric_card("Caution", str(caution_cnt))
with c4:
    render_metric_card("High risk", str(high_cnt))

is_light = get_theme_mode() == "Light"
plotly_tpl = "plotly_white" if is_light else "plotly_dark"

render_section_header("Classification distribution")
cls_counts = df["classification"].value_counts().reset_index()
cls_counts.columns = ["Classification", "Count"]
fig = px.bar(cls_counts, x="Classification", y="Count", template=plotly_tpl)
fig.update_layout(height=280, margin=dict(l=20, r=20, t=20, b=20))
st.plotly_chart(fig, use_container_width=True)
