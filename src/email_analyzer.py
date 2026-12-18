"""Safe .eml email parsing and header/authentication inspection for PhishLens."""

from dataclasses import dataclass, field
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
import re
from typing import List

MAX_EML_BYTES = 5 * 1024 * 1024  # 5 MB
_HTML_TAG_RE = re.compile(r"<[^>]+>")


@dataclass
class EmailAnalysisResult:
    from_display: str
    from_address: str
    reply_to: str
    return_path: str
    subject: str
    date: str
    message_id: str
    received_count: int
    spf_status: str
    dkim_status: str
    dmarc_status: str
    reply_to_mismatch: bool
    body_text: str
    attachments: List[dict] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def _extract_auth_result(header_val: str, mechanism: str) -> str:
    if not header_val:
        return "unknown"
    match = re.search(rf"\b{mechanism}=([a-zA-Z0-9_-]+)", header_val, re.IGNORECASE)
    return match.group(1).lower() if match else "unknown"


def _domain_of(addr: str) -> str:
    if "@" in addr:
        return addr.split("@", 1)[1].strip().lower()
    return ""


def parse_eml_bytes(raw_bytes: bytes) -> EmailAnalysisResult:
    """Safely parse .eml bytes without executing attachments or rendering HTML."""
    if not raw_bytes:
        raise ValueError("Empty email file.")
    if len(raw_bytes) > MAX_EML_BYTES:
        raise ValueError(f"Email file exceeds maximum size of {MAX_EML_BYTES // (1024 * 1024)} MB.")

    msg = BytesParser(policy=policy.default).parsebytes(raw_bytes)
    from_display, from_addr = parseaddr(str(msg.get("From", "")))
    _, reply_to_addr = parseaddr(str(msg.get("Reply-To", "")))
    _, return_path_addr = parseaddr(str(msg.get("Return-Path", "")))

    auth_header = str(msg.get("Authentication-Results", ""))
    spf = _extract_auth_result(auth_header, "spf")
    dkim = _extract_auth_result(auth_header, "dkim")
    dmarc = _extract_auth_result(auth_header, "dmarc")

    from_dom = _domain_of(from_addr)
    reply_dom = _domain_of(reply_to_addr)
    reply_mismatch = bool(from_dom and reply_dom and from_dom != reply_dom)

    warnings: List[str] = []
    if not from_addr:
        warnings.append("Missing or invalid From address.")
    if reply_mismatch:
        warnings.append(f"Reply-To domain ({reply_dom}) differs from From domain ({from_dom}).")
    for mech, val in (("SPF", spf), ("DKIM", dkim), ("DMARC", dmarc)):
        if val in ("fail", "softfail", "temperror", "permerror"):
            warnings.append(f"{mech} authentication reported '{val}'.")

    # Extract plain text safely; strip tags if only HTML exists
    body_parts: List[str] = []
    attachments: List[dict] = []
    if msg.is_multipart():
        for part in msg.walk():
            disp = str(part.get_content_disposition() or "").lower()
            ctype = part.get_content_type()
            if disp == "attachment" or part.get_filename():
                payload = part.get_payload(decode=True) or b""
                attachments.append(
                    {
                        "filename": str(part.get_filename() or "unnamed"),
                        "content_type": ctype,
                        "size_bytes": len(payload),
                    }
                )
            elif ctype == "text/plain":
                try:
                    body_parts.append(part.get_content())
                except Exception:
                    pass
            elif ctype == "text/html" and not body_parts:
                try:
                    body_parts.append(_HTML_TAG_RE.sub(" ", part.get_content()))
                except Exception:
                    pass
    else:
        try:
            raw_body = msg.get_content()
            if msg.get_content_type() == "text/html":
                raw_body = _HTML_TAG_RE.sub(" ", str(raw_body))
            body_parts.append(str(raw_body))
        except Exception:
            pass

    body_text = re.sub(r"\s+", " ", " ".join(body_parts)).strip()
    received_headers = msg.get_all("Received") or []

    return EmailAnalysisResult(
        from_display=from_display,
        from_address=from_addr,
        reply_to=reply_to_addr,
        return_path=return_path_addr,
        subject=str(msg.get("Subject", "")),
        date=str(msg.get("Date", "")),
        message_id=str(msg.get("Message-ID", "")),
        received_count=len(received_headers),
        spf_status=spf,
        dkim_status=dkim,
        dmarc_status=dmarc,
        reply_to_mismatch=reply_mismatch,
        body_text=body_text,
        attachments=attachments,
        warnings=warnings,
    )
