"""Text preprocessing utilities for PhishLens."""

import re
import unicodedata


_URL_PATTERN = re.compile(
    r"(?:https?://|www\.)[^\s<>\"'\]\)]+",
    re.IGNORECASE,
)
_WHITESPACE_PATTERN = re.compile(r"\s+")


def clean_text(text: str) -> str:
    """Normalize and clean input text for ML inference and training.

    - Normalizes Unicode (NFKC)
    - Replaces URLs with a canonical token ' __URL__ ' so the TF-IDF model
      learns URL presence without overfitting to specific random domains
    - Normalizes whitespace
    """
    if not isinstance(text, str):
        return ""
    normalized = unicodedata.normalize("NFKC", text)
    normalized = _URL_PATTERN.sub(" __URL__ ", normalized)
    normalized = _WHITESPACE_PATTERN.sub(" ", normalized).strip()
    return normalized


def validate_input_text(text: str, min_length: int = 3, max_length: int = 10000) -> tuple[bool, str]:
    """Validate user-submitted message text.

    Returns (is_valid, error_message).
    """
    if not isinstance(text, str):
        return False, "Input must be a text string."
    stripped = text.strip()
    if not stripped:
        return False, "Please enter a message to analyse."
    if len(stripped) < min_length:
        return False, f"Message is too short (minimum {min_length} characters)."
    if len(stripped) > max_length:
        return False, f"Message exceeds maximum allowed length of {max_length} characters."
    return True, ""
