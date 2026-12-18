"""Static URL extraction and heuristic inspection for PhishLens.

Never opens, visits, resolves, or downloads content from submitted URLs.
"""

import ipaddress
import re
from urllib.parse import urlparse

import tldextract

from src.schemas import URLIndicator, URLInspectionResult

_URL_EXTRACT_RE = re.compile(
    r"(?:https?://|www\.)[^\s<>\"'\]\)]+",
    re.IGNORECASE,
)

URL_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "rb.gy",
    "cutt.ly",
    "shorturl.at",
    "tiny.cc",
    "lnkd.in",
    "db.tt",
    "qr.ae",
}

SUSPICIOUS_QUERY_KEYS = {
    "token",
    "verify",
    "login",
    "signin",
    "redirect",
    "next",
    "url",
    "session",
    "auth",
    "password",
    "account",
    "confirm",
}


def extract_urls(text: str) -> list[str]:
    """Extract unique URLs from message text while preserving order."""
    if not text:
        return []
    raw_matches = _URL_EXTRACT_RE.findall(text)
    cleaned: list[str] = []
    seen: set[str] = set()
    for match in raw_matches:
        url = match.rstrip(".,;:!?")
        if url not in seen:
            seen.add(url)
            cleaned.append(url)
    return cleaned


def _is_ip_address(hostname: str) -> bool:
    host = hostname.strip("[]")
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def inspect_url(raw_url: str) -> URLInspectionResult:
    """Inspect a single URL using static lexical and structural heuristics."""
    normalized_url = raw_url if raw_url.lower().startswith(("http://", "https://")) else f"http://{raw_url}"
    indicators: list[URLIndicator] = []

    try:
        parsed = urlparse(normalized_url)
        hostname = (parsed.hostname or "").lower()
        scheme = (parsed.scheme or "").lower()
    except Exception:
        return URLInspectionResult(
            url=raw_url,
            hostname="",
            scheme="",
            risk_score=65.0,
            indicators=[
                URLIndicator(
                    name="Malformed URL",
                    description="The URL could not be parsed cleanly, which can indicate obfuscation.",
                    severity="strong",
                    score_contribution=65.0,
                )
            ],
            is_malformed=True,
        )

    if not hostname:
        return URLInspectionResult(
            url=raw_url,
            hostname="",
            scheme=scheme,
            risk_score=65.0,
            indicators=[
                URLIndicator(
                    name="Missing Hostname",
                    description="The URL lacks a valid hostname.",
                    severity="strong",
                    score_contribution=65.0,
                )
            ],
            is_malformed=True,
        )

    # 1. IP-address hostname & private/loopback SSRF check
    if _is_ip_address(hostname):
        ip_obj = ipaddress.ip_address(hostname.strip("[]"))
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local:
            indicators.append(
                URLIndicator(
                    name="Private / Loopback IP Target",
                    description="Points to a private, loopback, or link-local IP address (blocked from resolution).",
                    severity="strong",
                    score_contribution=45.0,
                )
            )
        else:
            indicators.append(
                URLIndicator(
                    name="IP-Address Hostname",
                    description="Uses a raw IP address instead of a domain name, a common phishing evasion technique.",
                    severity="strong",
                    score_contribution=40.0,
                )
            )

    # 1b. Non-ASCII / Unicode lookalike characters in hostname
    if any(ord(ch) > 127 for ch in hostname):
        indicators.append(
            URLIndicator(
                name="Unicode Lookalike Hostname",
                description="Contains non-ASCII Unicode characters in the hostname, which can spoof legitimate domains.",
                severity="strong",
                score_contribution=35.0,
            )
        )

    # 1c. Embedded credentials or suspicious non-standard port
    if parsed.username or parsed.password:
        indicators.append(
            URLIndicator(
                name="Embedded Credentials",
                description="Contains username/password credentials in the URL authority.",
                severity="strong",
                score_contribution=35.0,
            )
        )
    try:
        port = parsed.port
    except ValueError:
        port = None
    if port is not None and port not in (80, 443):
        indicators.append(
            URLIndicator(
                name="Non-Standard Port",
                description=f"Uses unusual port :{port} instead of standard HTTP/HTTPS ports.",
                severity="moderate",
                score_contribution=20.0,
            )
        )

    # 2. Punycode / IDN homograph indicator
    if "xn--" in hostname:
        indicators.append(
            URLIndicator(
                name="Punycode Domain",
                description="Contains 'xn--' Punycode encoding, which can be used to spoof lookalike domains.",
                severity="strong",
                score_contribution=35.0,
            )
        )

    # 3. URL shortener
    ext = tldextract.extract(hostname)
    registered_domain = f"{ext.domain}.{ext.suffix}".lower() if ext.suffix else hostname
    if registered_domain in URL_SHORTENERS or hostname in URL_SHORTENERS:
        indicators.append(
            URLIndicator(
                name="URL Shortener",
                description="Uses a link-shortening service that hides the true destination.",
                severity="moderate",
                score_contribution=30.0,
            )
        )

    # 4. Unusual subdomain depth
    subdomain_parts = [p for p in ext.subdomain.split(".") if p] if ext.subdomain else []
    if len(subdomain_parts) >= 3:
        indicators.append(
            URLIndicator(
                name="Deep Subdomain Nesting",
                description=f"Contains {len(subdomain_parts)} subdomain levels, often used to mimic trusted brands.",
                severity="moderate",
                score_contribution=20.0,
            )
        )

    # 5. Excessive URL length
    if len(raw_url) > 75:
        indicators.append(
            URLIndicator(
                name="Excessive URL Length",
                description=f"URL length ({len(raw_url)} chars) exceeds 75 characters, which may obscure the destination.",
                severity="weak",
                score_contribution=15.0,
            )
        )

    # 6. Suspicious formatting (@ symbol or encoded characters)
    if "@" in raw_url:
        indicators.append(
            URLIndicator(
                name="Embedded '@' Symbol",
                description="Contains '@' in the URL, which can mislead users about the actual target host.",
                severity="strong",
                score_contribution=35.0,
            )
        )
    if raw_url.count("%") >= 3:
        indicators.append(
            URLIndicator(
                name="Heavy URL Encoding",
                description="Contains multiple percent-encoded characters, which can obfuscate the link.",
                severity="moderate",
                score_contribution=15.0,
            )
        )

    # 7. Unusual query parameters
    query_lower = (parsed.query or "").lower()
    matched_keys = [k for k in SUSPICIOUS_QUERY_KEYS if f"{k}=" in query_lower]
    if matched_keys:
        indicators.append(
            URLIndicator(
                name="Sensitive Query Parameters",
                description=f"Query string includes sensitive parameters ({', '.join(matched_keys[:3])}).",
                severity="moderate",
                score_contribution=15.0,
            )
        )

    # 8. Missing HTTPS (weak warning only; HTTPS never proves legitimacy)
    if scheme != "https":
        indicators.append(
            URLIndicator(
                name="Missing HTTPS",
                description="Uses unencrypted HTTP rather than HTTPS (weak signal; note that HTTPS does not prove a site is safe).",
                severity="weak",
                score_contribution=10.0,
            )
        )

    total_score = min(100.0, sum(ind.score_contribution for ind in indicators))
    return URLInspectionResult(
        url=raw_url,
        hostname=hostname,
        scheme=scheme,
        risk_score=round(total_score, 1),
        indicators=indicators,
        is_malformed=False,
    )


def inspect_urls(text: str) -> list[URLInspectionResult]:
    """Extract and inspect all URLs in the submitted text."""
    return [inspect_url(u) for u in extract_urls(text)]
