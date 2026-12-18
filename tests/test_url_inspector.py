"""Unit tests for static URL extraction and heuristic inspection."""

from src.url_inspector import extract_urls, inspect_url


def test_extract_urls_multiple_and_none():
    assert extract_urls("Hello, no links here.") == []
    urls = extract_urls("Visit https://a.com and http://bit.ly/abc.")
    assert urls == ["https://a.com", "http://bit.ly/abc"]


def test_inspect_url_ip_and_missing_https():
    res = inspect_url("http://8.8.8.8/login?verify=1")
    names = {i.name for i in res.indicators}
    assert "IP-Address Hostname" in names
    assert "Missing HTTPS" in names
    assert "Sensitive Query Parameters" in names
    assert res.risk_score > 0


def test_inspect_url_shortener_and_punycode():
    short_res = inspect_url("https://bit.ly/3xTest")
    assert any(i.name == "URL Shortener" for i in short_res.indicators)

    puny_res = inspect_url("https://xn--pple-43d.com/signin")
    assert any(i.name == "Punycode Domain" for i in puny_res.indicators)


def test_inspect_malformed_url():
    res = inspect_url("http://[::1")
    assert res.is_malformed
    assert res.risk_score >= 60.0


def test_inspect_url_private_ip_port_and_credentials():
    res = inspect_url("http://admin:secret@127.0.0.1:8443/login")
    names = {i.name for i in res.indicators}
    assert "Private / Loopback IP Target" in names
    assert "Embedded Credentials" in names
    assert "Non-Standard Port" in names
