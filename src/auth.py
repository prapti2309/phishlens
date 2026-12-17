"""Supabase Auth (GoTrue REST) & Demo Mode session management for PhishLens."""

from dataclasses import dataclass
import os
from typing import Optional

import requests
import streamlit as st


@dataclass
class AuthUser:
    user_id: str
    email: str
    created_at: str = ""
    access_token: str = ""
    refresh_token: str = ""


def _get_supabase_config() -> tuple[Optional[str], Optional[str]]:
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_ANON_KEY")
    try:
        if not url and "SUPABASE_URL" in st.secrets:
            url = str(st.secrets["SUPABASE_URL"])
        if not key and "SUPABASE_ANON_KEY" in st.secrets:
            key = str(st.secrets["SUPABASE_ANON_KEY"])
    except Exception:
        pass
    return url, key


def is_auth_configured() -> bool:
    url, key = _get_supabase_config()
    return bool(url and key)


def is_demo_mode() -> bool:
    return bool(st.session_state.get("demo_mode", False))


def get_current_user() -> Optional[AuthUser]:
    user = st.session_state.get("auth_user")
    return user if isinstance(user, AuthUser) else None


def enable_demo_mode() -> None:
    st.session_state["auth_user"] = None
    st.session_state["demo_mode"] = True


def sign_out() -> None:
    url, key = _get_supabase_config()
    user = get_current_user()
    if url and key and user and user.access_token:
        try:
            requests.post(
                f"{url.rstrip('/')}/auth/v1/logout",
                headers={"apikey": key, "Authorization": f"Bearer {user.access_token}"},
                timeout=10,
            )
        except Exception:
            pass
    st.session_state["auth_user"] = None
    st.session_state["demo_mode"] = False


def sign_in_with_password(email: str, password: str) -> tuple[bool, str]:
    url, key = _get_supabase_config()
    if not url or not key:
        return False, "Supabase Auth is not configured (missing SUPABASE_URL / SUPABASE_ANON_KEY)."
    try:
        resp = requests.post(
            f"{url.rstrip('/')}/auth/v1/token?grant_type=password",
            headers={"apikey": key, "Content-Type": "application/json"},
            json={"email": email.strip(), "password": password},
            timeout=15,
        )
        data = resp.json()
        if resp.status_code != 200:
            return False, data.get("error_description") or data.get("msg") or "Invalid credentials."
        u = data.get("user", {})
        st.session_state["auth_user"] = AuthUser(
            user_id=str(u.get("id", "")),
            email=str(u.get("email", email.strip())),
            created_at=str(u.get("created_at", "")),
            access_token=str(data.get("access_token", "")),
            refresh_token=str(data.get("refresh_token", "")),
        )
        st.session_state["demo_mode"] = False
        return True, "Signed in successfully."
    except Exception as exc:
        return False, f"Authentication request failed: {exc}"


def sign_up_with_password(email: str, password: str) -> tuple[bool, str]:
    url, key = _get_supabase_config()
    if not url or not key:
        return False, "Supabase Auth is not configured (missing SUPABASE_URL / SUPABASE_ANON_KEY)."
    try:
        resp = requests.post(
            f"{url.rstrip('/')}/auth/v1/signup",
            headers={"apikey": key, "Content-Type": "application/json"},
            json={"email": email.strip(), "password": password},
            timeout=15,
        )
        data = resp.json()
        if resp.status_code not in (200, 201):
            return False, data.get("msg") or data.get("error_description") or "Registration failed."
        return True, "Account created. Please check your email to verify your address before signing in."
    except Exception as exc:
        return False, f"Registration request failed: {exc}"


def send_password_reset(email: str) -> tuple[bool, str]:
    url, key = _get_supabase_config()
    if not url or not key:
        return False, "Supabase Auth is not configured."
    try:
        resp = requests.post(
            f"{url.rstrip('/')}/auth/v1/recover",
            headers={"apikey": key, "Content-Type": "application/json"},
            json={"email": email.strip()},
            timeout=15,
        )
        if resp.status_code not in (200, 204):
            return False, "Could not send password reset email."
        return True, "If an account exists for that email, a password reset link has been sent."
    except Exception as exc:
        return False, f"Password reset request failed: {exc}"


def update_password(new_password: str) -> tuple[bool, str]:
    url, key = _get_supabase_config()
    user = get_current_user()
    if not url or not key or not user or not user.access_token:
        return False, "You must be signed in to update your password."
    try:
        resp = requests.put(
            f"{url.rstrip('/')}/auth/v1/user",
            headers={
                "apikey": key,
                "Authorization": f"Bearer {user.access_token}",
                "Content-Type": "application/json",
            },
            json={"password": new_password},
            timeout=15,
        )
        if resp.status_code != 200:
            return False, "Failed to update password."
        return True, "Password updated successfully."
    except Exception as exc:
        return False, f"Password update failed: {exc}"
