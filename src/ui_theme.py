"""Signal Noir 2.0 design tokens, custom navigation, and reusable UI components."""

import html
import json
import re
from typing import List, Optional

import streamlit as st

from src.config import METADATA_PATH, MODEL_PATH


def get_authoritative_model_version() -> str:
    """Read the authoritative model version from models/model_metadata.json."""
    if METADATA_PATH.exists():
        try:
            meta = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
            return str(meta.get("model_version", "unknown"))
        except Exception:
            return "unknown"
    return "not loaded"


def apply_signal_noir_theme() -> None:
    """Inject Signal Noir 2.0 CSS tokens and component styles."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {
            --bg: #0B0D10;
            --sidebar: #10141A;
            --surface: #151A21;
            --elevated: #1B222B;
            --border: #27313B;
            --accent: #36D6E7;
            --text: #F3F5F7;
            --muted: #929BA8;
            --danger: #FF5C64;
            --warning: #F4B942;
            --success: #45C99A;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg);
            color: var(--text);
        }

        .stApp {
            background-color: var(--bg);
        }

        section[data-testid="stSidebar"] {
            background-color: var(--sidebar);
            border-right: 1px solid var(--border);
        }

        /* Textarea & inputs */
        textarea, input[type="text"] {
            background-color: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 8px !important;
            color: var(--text) !important;
        }

        textarea:focus, input[type="text"]:focus {
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 1px var(--accent) !important;
        }

        /* Primary button */
        button[kind="primary"] {
            background-color: var(--accent) !important;
            color: #0B0D10 !important;
            font-weight: 600 !important;
            border: none !important;
            border-radius: 6px !important;
            transition: opacity 0.15s ease, transform 0.1s ease !important;
        }

        button[kind="primary"]:hover {
            opacity: 0.9 !important;
        }

        button:focus-visible, input:focus-visible, textarea:focus-visible, select:focus-visible {
            outline: 2px solid var(--accent) !important;
            outline-offset: 2px !important;
        }

        .sn-card {
            background-color: var(--surface);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 1.15rem 1.25rem;
            margin-bottom: 1rem;
        }

        .sn-elevated {
            background-color: var(--elevated);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 0.9rem 1.05rem;
        }

        .sn-muted {
            color: var(--muted);
            font-size: 0.85rem;
        }

        .sn-section-title {
            font-size: 0.95rem;
            font-weight: 600;
            color: var(--text);
            margin: 1.25rem 0 0.6rem 0;
            letter-spacing: -0.01em;
        }

        .sn-badge {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 4px;
            font-size: 0.78rem;
            font-weight: 600;
        }

        .sn-badge-high {
            background-color: rgba(255, 92, 100, 0.14);
            color: #FF5C64;
            border: 1px solid rgba(255, 92, 100, 0.35);
        }

        .sn-badge-caution {
            background-color: rgba(244, 185, 66, 0.14);
            color: #F4B942;
            border: 1px solid rgba(244, 185, 66, 0.35);
        }

        .sn-badge-low {
            background-color: rgba(69, 201, 154, 0.14);
            color: #45C99A;
            border: 1px solid rgba(69, 201, 154, 0.35);
        }

        .sn-bar-track {
            width: 100%;
            height: 6px;
            background-color: var(--elevated);
            border-radius: 999px;
            overflow: hidden;
            margin-top: 0.65rem;
        }

        .sn-bar-fill {
            height: 100%;
            border-radius: 999px;
        }

        .pl-highlight {
            background-color: rgba(255, 92, 100, 0.22);
            color: #F3F5F7;
            border-bottom: 1px solid #FF5C64;
            padding: 0.05rem 0.25rem;
            border-radius: 3px;
        }

        .sn-status-dot {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            margin-right: 6px;
        }

        @media (max-width: 768px) {
            .sn-card, .sn-elevated {
                padding: 0.85rem 0.9rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_status(active_page: str = "Analyse") -> None:
    """Render Signal Noir 2.0 branding, custom navigation, and model status."""
    with st.sidebar:
        st.markdown(
            """
            <div style="padding: 0.25rem 0 0.9rem 0; border-bottom: 1px solid #27313B; margin-bottom: 0.85rem;">
                <div style="font-size: 1.2rem; font-weight: 700; color: #F3F5F7; letter-spacing: -0.02em;">
                    Phish<span style="color: #36D6E7;">Lens</span>
                </div>
                <div style="font-size: 0.76rem; color: #929BA8; margin-top: 2px;">
                    Explainable Threat Detection
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        from src.auth import get_current_user, is_auth_configured, is_demo_mode, sign_out

        user = get_current_user()
        demo = is_demo_mode()
        auth_enabled = is_auth_configured()

        if user or demo or not auth_enabled:
            st.markdown('<div class="sn-muted" style="font-size:0.7rem; letter-spacing:0.06em; margin:0.4rem 0 0.2rem 0;">WORKSPACE</div>', unsafe_allow_html=True)
            st.page_link("app.py", label="Analyse", icon=":material/shield:")
            st.page_link("pages/1_History.py", label="History", icon=":material/history:")
            st.page_link("pages/2_Model_Insights.py", label="Model Insights", icon=":material/analytics:")

            st.markdown('<div class="sn-muted" style="font-size:0.7rem; letter-spacing:0.06em; margin:0.8rem 0 0.2rem 0;">INFORMATION</div>', unsafe_allow_html=True)
            st.page_link("pages/3_About.py", label="About", icon=":material/info:")

            st.markdown('<div class="sn-muted" style="font-size:0.7rem; letter-spacing:0.06em; margin:0.8rem 0 0.2rem 0;">ACCOUNT</div>', unsafe_allow_html=True)
            if user:
                st.page_link("pages/6_Account.py", label="Account", icon=":material/person:")
                if st.button("Sign out", use_container_width=True):
                    sign_out()
                    st.rerun()
            else:
                st.page_link("pages/4_Login.py", label="Login", icon=":material/login:")
                st.page_link("pages/5_Signup.py", label="Sign up", icon=":material/person_add:")
        else:
            st.page_link("pages/4_Login.py", label="Login", icon=":material/login:")
            st.page_link("pages/5_Signup.py", label="Sign up", icon=":material/person_add:")

        model_ready = MODEL_PATH.exists() and METADATA_PATH.exists()
        version = get_authoritative_model_version()
        dot_color = "#45C99A" if model_ready else "#FF5C64"
        status_text = f"Model v{version} ready" if model_ready else "Model not loaded"
        st.markdown(
            f"""
            <div style="font-size: 0.78rem; color: #929BA8; margin-top: 1.5rem; padding-top: 0.75rem; border-top: 1px solid #27313B;">
                <span class="sn-status-dot" style="background-color: {dot_color};"></span>
                {status_text}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_metric_card(label: str, value: str, subtext: Optional[str] = None) -> None:
    sub_html = f'<div class="sn-muted" style="font-size:0.76rem; margin-top:0.2rem;">{subtext}</div>' if subtext else ""
    st.markdown(
        f"""
        <div class="sn-elevated">
            <div class="sn-muted">{label}</div>
            <div style="font-size:1.35rem; font-weight:600; margin-top:0.2rem; color:#F3F5F7;">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str) -> None:
    st.markdown(f'<div class="sn-section-title">{title}</div>', unsafe_allow_html=True)


def render_empty_state(message: str) -> None:
    st.markdown(
        f'<div class="sn-card sn-muted" style="text-align:center; padding:1.5rem;">{message}</div>',
        unsafe_allow_html=True,
    )


def highlight_phrases_html(text: str, phrases: List[str]) -> str:
    """Safely escape text and highlight detected suspicious phrases."""
    escaped = html.escape(text)
    if not phrases:
        return escaped
    sorted_phrases = sorted(set(phrases), key=len, reverse=True)
    for phrase in sorted_phrases:
        escaped_phrase = html.escape(phrase)
        pattern = re.compile(re.escape(escaped_phrase), re.IGNORECASE)
        escaped = pattern.sub(
            lambda m: f'<span class="pl-highlight">{m.group(0)}</span>',
            escaped,
        )
    return escaped
