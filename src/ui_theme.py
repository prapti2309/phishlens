"""Signal Noir 2.0 design tokens, custom navigation, and reusable UI components."""

import html
import json
import re
from typing import List, Optional

import streamlit as st

from src.config import BASE_DIR, METADATA_PATH, MODEL_PATH

_PREFS_PATH = BASE_DIR / ".phishlens_prefs.json"


def get_theme_mode() -> str:
    """Return persisted theme mode ('Dark', 'Light', or 'System')."""
    if "theme_mode" in st.session_state:
        return str(st.session_state["theme_mode"])
    if _PREFS_PATH.exists():
        try:
            data = json.loads(_PREFS_PATH.read_text(encoding="utf-8"))
            mode = str(data.get("theme_mode", "Dark"))
            if mode in {"Dark", "Light", "System"}:
                st.session_state["theme_mode"] = mode
                return mode
        except Exception:
            pass
    st.session_state["theme_mode"] = "Dark"
    return "Dark"


def set_theme_mode(mode: str) -> None:
    """Persist theme mode in session_state and local preferences."""
    if mode not in {"Dark", "Light", "System"}:
        return
    st.session_state["theme_mode"] = mode
    try:
        _PREFS_PATH.write_text(json.dumps({"theme_mode": mode}), encoding="utf-8")
    except Exception:
        pass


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
    """Inject Signal Noir CSS tokens for Dark, Light, or System theme."""
    mode = get_theme_mode()
    dark_vars = """
        --bg: #0B0D10;
        --sidebar: #11151B;
        --surface: #11151B;
        --elevated: #171D25;
        --border: #252D37;
        --accent: #36D6E5;
        --accent-fg: #0B0D10;
        --text: #F1F5F9;
        --muted: #929EAD;
        --danger: #F16B75;
        --danger-bg: rgba(241, 107, 117, 0.14);
        --warning: #F2B84B;
        --warning-bg: rgba(242, 184, 75, 0.14);
        --success: #39C98A;
        --success-bg: rgba(57, 201, 138, 0.14);
    """
    light_vars = """
        --bg: #F6F8FA;
        --sidebar: #FFFFFF;
        --surface: #FFFFFF;
        --elevated: #FFFFFF;
        --border: #E2E8F0;
        --accent: #087F8C;
        --accent-fg: #FFFFFF;
        --text: #17212B;
        --muted: #64748B;
        --danger: #DC2626;
        --danger-bg: rgba(220, 38, 38, 0.10);
        --warning: #D97706;
        --warning-bg: rgba(217, 119, 6, 0.10);
        --success: #059669;
        --success-bg: rgba(5, 150, 105, 0.10);
    """
    if mode == "Light":
        theme_css = f":root {{ {light_vars} }}"
    elif mode == "System":
        theme_css = f":root {{ {dark_vars} }} @media (prefers-color-scheme: light) {{ :root {{ {light_vars} }} }}"
    else:
        theme_css = f":root {{ {dark_vars} }}"

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        __THEME_CSS__

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg);
            color: var(--text);
        }

        .stApp {
            background-color: var(--bg);
            color: var(--text);
            overflow-x: hidden;
        }

        .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp li, .stApp .stMarkdown {
            color: var(--text);
        }

        .stApp ::placeholder {
            color: var(--muted) !important;
            opacity: 1 !important;
        }

        div[data-baseweb="select"] > div,
        div[data-testid="stExpander"] {
            background-color: var(--surface) !important;
            border-color: var(--border) !important;
            color: var(--text) !important;
        }

        button[kind="secondary"] {
            background-color: var(--surface) !important;
            border: 1px solid var(--border) !important;
            color: var(--text) !important;
            min-height: 40px;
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
            color: var(--accent-fg) !important;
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
            background-color: var(--danger-bg);
            color: var(--danger);
            border: 1px solid var(--danger);
        }

        .sn-badge-caution {
            background-color: var(--warning-bg);
            color: var(--warning);
            border: 1px solid var(--warning);
        }

        .sn-badge-low {
            background-color: var(--success-bg);
            color: var(--success);
            border: 1px solid var(--success);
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
        """.replace("__THEME_CSS__", theme_css),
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
            st.page_link("pages/8_Email_Analyzer.py", label="Email Analyzer", icon=":material/mail:")
            st.page_link("pages/9_QR_Scanner.py", label="QR Scanner", icon=":material/qr_code_scanner:")
            st.page_link("pages/1_History.py", label="History", icon=":material/history:")
            st.page_link("pages/10_Threat_Analytics.py", label="Threat Analytics", icon=":material/bar_chart:")
            st.page_link("pages/2_Model_Insights.py", label="Model Insights", icon=":material/analytics:")

            st.markdown('<div class="sn-muted" style="font-size:0.7rem; letter-spacing:0.06em; margin:0.8rem 0 0.2rem 0;">INFORMATION</div>', unsafe_allow_html=True)
            st.page_link("pages/3_About.py", label="About", icon=":material/info:")

            st.markdown('<div class="sn-muted" style="font-size:0.7rem; letter-spacing:0.06em; margin:0.8rem 0 0.2rem 0;">ACCOUNT</div>', unsafe_allow_html=True)
            if user:
                st.page_link("pages/6_Account.py", label="Account", icon=":material/person:")
                st.page_link("pages/7_Settings.py", label="Settings", icon=":material/settings:")
                if st.button("Sign out", use_container_width=True):
                    sign_out()
                    st.rerun()
            else:
                st.page_link("pages/7_Settings.py", label="Settings", icon=":material/settings:")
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
            <div style="font-size:1.35rem; font-weight:600; margin-top:0.2rem; color:var(--text);">{value}</div>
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
