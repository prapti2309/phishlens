"""PhishLens — Page 3: Model Insights."""

import json

import plotly.graph_objects as go
import streamlit as st

from src.config import METADATA_PATH
from src.ui_theme import (
    apply_signal_noir_theme,
    get_theme_mode,
    render_metric_card,
    render_section_header,
    render_sidebar_status,
)

st.set_page_config(page_title="PhishLens — Model Insights", page_icon="🛡️", layout="wide")
apply_signal_noir_theme()
render_sidebar_status("Model Insights")

st.markdown(
    """
    <div style="margin-bottom: 1.25rem;">
        <h2 style="margin: 0 0 0.25rem 0; font-weight: 700; letter-spacing: -0.02em;">Model Insights</h2>
        <p class="sn-muted" style="margin: 0;">Held-out test set evaluation metrics and dataset provenance from model artefacts.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not METADATA_PATH.exists():
    st.error("Model metadata not found. Run `python src/train.py` to train and evaluate the model.")
    st.stop()

meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
if "test_metrics" not in meta or "model_version" not in meta:
    st.error("Authoritative evaluation metrics are unavailable in model_metadata.json.")
    st.stop()

st.caption(
    "Note: These are fixed held-out test set benchmark metrics for the active production model—they do not change when individual messages are analysed."
)
metrics = meta["test_metrics"]
cm = metrics["confusion_matrix"]
dist = meta["class_distribution"]

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_metric_card("Accuracy", f"{metrics['accuracy']:.4f}")
with c2:
    render_metric_card("Precision", f"{metrics['precision']:.4f}")
with c3:
    render_metric_card("Recall", f"{metrics['recall']:.4f}")
with c4:
    render_metric_card("F1-Score", f"{metrics['f1_score']:.4f}")

st.write("")
c5, c6, c7, c8 = st.columns(4)
with c5:
    render_metric_card("ROC-AUC", f"{metrics['roc_auc']:.4f}")
with c6:
    render_metric_card("PR-AUC", f"{metrics['pr_auc']:.4f}")
with c7:
    render_metric_card("False Positive Rate", f"{metrics['false_positive_rate']:.4f}")
with c8:
    render_metric_card("False Negative Rate", f"{metrics['false_negative_rate']:.4f}")

st.markdown("---")

col_cm, col_info = st.columns([1.1, 1])

with col_cm:
    render_section_header("Confusion Matrix (Held-Out Test Set)")
    is_light = get_theme_mode() == "Light"
    cm_bg = "#FFFFFF" if is_light else "#151A21"
    cm_paper = "#F6F8FA" if is_light else "#0B0D10"
    cm_text = "#17212B" if is_light else "#F1F5F9"
    cm_accent = "#087F8C" if is_light else "#36D6E5"
    fig = go.Figure(
        data=go.Heatmap(
            z=[[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]],
            x=["Predicted Legitimate", "Predicted Phishing/Scam"],
            y=["Actual Legitimate", "Actual Phishing/Scam"],
            text=[[f"TN: {cm['tn']}", f"FP: {cm['fp']}"], [f"FN: {cm['fn']}", f"TP: {cm['tp']}"]],
            texttemplate="%{text}",
            colorscale=[[0, cm_bg], [1, cm_accent]],
            showscale=False,
        )
    )
    fig.update_layout(
        paper_bgcolor=cm_paper,
        plot_bgcolor=cm_bg,
        font=dict(color=cm_text),
        height=300,
        margin=dict(l=20, r=20, t=20, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

with col_info:
    render_section_header("Training & Dataset Details")
    st.markdown(
        f"""
        <div class="sn-card" style="line-height:1.7;">
            <div><strong>Model:</strong> {meta.get('model_name', 'TF-IDF + LogisticRegression')}</div>
            <div><strong>Version:</strong> <code>v{meta['model_version']}</code> (Dataset <code>{meta.get('dataset_version', '1.0.0')}</code>)</div>
            <div><strong>Dataset:</strong> {meta['dataset']}</div>
            <div><strong>Total samples:</strong> {meta['total_samples']:,} ({meta['split_sizes']['train']:,} train / {meta['split_sizes']['val']:,} val / {meta['split_sizes']['test']:,} test)</div>
            <div><strong>Train class balance:</strong> {dist['train_legitimate']:,} Legitimate · {dist['train_phishing_scam']:,} Phishing/Scam</div>
            <div><strong>Selected threshold:</strong> <code>{meta['selected_threshold']}</code></div>
            <div><strong>Trained at (UTC):</strong> <code>{meta['trained_at']}</code></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
