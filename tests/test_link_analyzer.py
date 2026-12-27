
import pytest
import requests
from unittest.mock import Mock

from app.services.link_analyzer import (
    validate_url,
    fetch_webpage,
    extract_field,
)


@pytest.mark.parametrize("url", ["", "   ", None, 123])
def test_reject_invalid_url_input(url):
    with pytest.raises(ValueError):
        validate_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "ftp://example.com",
        "file:///etc/passwd",
        "javascript:alert(1)",
        "data:text/html,test",
    ],
)
def test_reject_unsupported_schemes(url):
    with pytest.raises(ValueError):
        validate_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost",
        "http://localhost:8080",
        "http://example.localhost",
    ],
)
def test_reject_localhost(url):
    with pytest.raises(ValueError):
        validate_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "http://user:password@example.com",
        "http://example.com:8080",
    ],
)
def test_reject_credentials_and_unsupported_ports(url):
    with pytest.raises(ValueError):
        validate_url(url)


def test_reject_private_ip_address(monkeypatch):
    monkeypatch.setattr(
        "app.services.link_analyzer.socket.getaddrinfo",
        lambda *args, **kwargs: [
            (2, 1, 6, "", ("127.0.0.1", 0))
        ],
    )

    with pytest.raises(ValueError, match="Private or restricted"):
        validate_url("http://example.com")


def test_reject_mixed_public_and_private_dns_results(monkeypatch):
    monkeypatch.setattr(
        "app.services.link_analyzer.socket.getaddrinfo",
        lambda *args, **kwargs: [
            (2, 1, 6, "", ("93.184.216.34", 0)),
            (2, 1, 6, "", ("192.168.1.10", 0)),
        ],
    )

    with pytest.raises(ValueError, match="Private or restricted"):
        validate_url("http://example.com")


def test_reject_unresolvable_hostname(monkeypatch):
    import socket

    def fail_dns(*args, **kwargs):
        raise socket.gaierror("DNS failure")

    monkeypatch.setattr(
        "app.services.link_analyzer.socket.getaddrinfo",
        fail_dns,
    )

    with pytest.raises(ValueError, match="could not be found"):
        validate_url("http://example.com")


def test_accept_public_hostname(monkeypatch):
    monkeypatch.setattr(
        "app.services.link_analyzer.socket.getaddrinfo",
        lambda *args, **kwargs: [
            (2, 1, 6, "", ("93.184.216.34", 0))
        ],
    )

    assert validate_url("https://example.com") == "https://example.com"


def test_fetch_rejects_non_html_response(monkeypatch):
    response = Mock()
    response.is_redirect = False
    response.is_permanent_redirect = False
    response.headers = {"Content-Type": "application/pdf"}

    monkeypatch.setattr(
        "app.services.link_analyzer.validate_url",
        lambda url: url,
    )
    monkeypatch.setattr(
        "app.services.link_analyzer.requests.Session.get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="HTML webpage"):
        fetch_webpage("https://example.com")


def test_fetch_rejects_large_content_length(monkeypatch):
    response = Mock()
    response.is_redirect = False
    response.is_permanent_redirect = False
    response.headers = {
        "Content-Type": "text/html",
        "Content-Length": "4000000",
    }

    monkeypatch.setattr(
        "app.services.link_analyzer.validate_url",
        lambda url: url,
    )
    monkeypatch.setattr(
        "app.services.link_analyzer.requests.Session.get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="too large"):
        fetch_webpage("https://example.com")


def test_fetch_rejects_oversized_stream(monkeypatch):
    response = Mock()
    response.is_redirect = False
    response.is_permanent_redirect = False
    response.headers = {"Content-Type": "text/html"}
    response.iter_content.return_value = [b"x" * 3_000_001]

    monkeypatch.setattr(
        "app.services.link_analyzer.validate_url",
        lambda url: url,
    )
    monkeypatch.setattr(
        "app.services.link_analyzer.requests.Session.get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="exceeds the allowed size"):
        fetch_webpage("https://example.com")


def test_fetch_rejects_missing_redirect_location(monkeypatch):
    response = Mock()
    response.is_redirect = True
    response.is_permanent_redirect = False
    response.headers = {}

    monkeypatch.setattr(
        "app.services.link_analyzer.validate_url",
        lambda url: url,
    )
    monkeypatch.setattr(
        "app.services.link_analyzer.requests.Session.get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="redirect"):
        fetch_webpage("https://example.com")


def test_fetch_rejects_too_many_redirects(monkeypatch):
    response = Mock()
    response.is_redirect = True
    response.is_permanent_redirect = False
    response.headers = {"Location": "/redirect"}

    monkeypatch.setattr(
        "app.services.link_analyzer.validate_url",
        lambda url: url,
    )
    monkeypatch.setattr(
        "app.services.link_analyzer.requests.Session.get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="Too many redirects"):
        fetch_webpage("https://example.com")


def test_fetch_handles_timeout(monkeypatch):
    monkeypatch.setattr(
        "app.services.link_analyzer.validate_url",
        lambda url: url,
    )

    def raise_timeout(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        "app.services.link_analyzer.requests.Session.get",
        raise_timeout,
    )

    with pytest.raises(ValueError, match="too long"):
        fetch_webpage("https://example.com")


def test_extract_field_finds_keyword():
    text = "Duration: 8 weeks\nProvider: Google"

    result = extract_field(text, ["duration"])

    assert result == "Duration: 8 weeks"


def test_extract_field_returns_not_found():
    result = extract_field("Python certification", ["Duration"])

    assert result == "Not found on webpage"


def test_extract_field_skips_long_lines():
    text = "Duration: " + ("A" * 500)

    result = extract_field(text, ["Duration"])

    assert result == "Not found on webpage"

def test_fetch_rejects_redirect_to_private_ip(monkeypatch):
    calls = []

    def mock_validate(url):
        calls.append(url)

        if "127.0.0.1" in url:
            raise ValueError("Private or restricted network addresses are not allowed.")

        return url

    response = Mock()
    response.is_redirect = True
    response.is_permanent_redirect = False
    response.headers = {
        "Location": "http://127.0.0.1/admin"
    }

    monkeypatch.setattr(
        "app.services.link_analyzer.validate_url",
        mock_validate,
    )

    monkeypatch.setattr(
        "app.services.link_analyzer.requests.Session.get",
        lambda *args, **kwargs: response,
    )

    with pytest.raises(ValueError, match="Private or restricted"):
        fetch_webpage("https://example.com")

    assert len(calls) == 3  