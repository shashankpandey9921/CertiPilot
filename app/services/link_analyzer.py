
import ipaddress
import re
import socket

from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


MAX_RESPONSE_SIZE = 3_000_000
MAX_REDIRECTS = 3
REQUEST_TIMEOUT = 12


def validate_url(url):
    """Validate a public HTTP/HTTPS URL and reject private network hosts."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("Please enter a URL.")

    parsed = urlparse(url.strip())

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS links are supported.")

    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Invalid URL.")

    if parsed.port not in (None, 80, 443):
        raise ValueError("This URL uses an unsupported port.")

    hostname = parsed.hostname.rstrip(".").lower()

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Local addresses are not allowed.")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )
    except socket.gaierror:
        raise ValueError("The website address could not be found.")

    if not addresses:
        raise ValueError("The website address could not be found.")

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise ValueError("Private or restricted network addresses are not allowed.")

    return url.strip()


def fetch_webpage(url):
    """Fetch a public webpage with redirect and response-size limits."""

    current_url = validate_url(url)

    session = requests.Session()
    session.trust_env = False

    headers = {
        "User-Agent": "CertiPilotAI/1.0 (Certification Information Reader)",
        "Accept": "text/html,application/xhtml+xml"
    }

    try:
        for redirect_number in range(MAX_REDIRECTS + 1):

            current_url = validate_url(current_url)

            response = session.get(
                current_url,
                headers=headers,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
                stream=True
            )

            if response.is_redirect or response.is_permanent_redirect:
                location = response.headers.get("Location")
                response.close()

                if not location:
                    raise ValueError("Invalid website redirect.")

                if redirect_number == MAX_REDIRECTS:
                    raise ValueError("Too many redirects.")

                current_url = urljoin(current_url, location)
                continue

            response.raise_for_status()

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "text/html" not in content_type and "application/xhtml+xml" not in content_type:
                response.close()
                raise ValueError("This link does not point to an HTML webpage.")

            content_length = response.headers.get("Content-Length")

            if content_length and int(content_length) > MAX_RESPONSE_SIZE:
                response.close()
                raise ValueError("The webpage is too large to analyze.")

            content = bytearray()

            for chunk in response.iter_content(chunk_size=8192):
                content.extend(chunk)

                if len(content) > MAX_RESPONSE_SIZE:
                    response.close()
                    raise ValueError("The webpage exceeds the allowed size.")

            response.close()

            return bytes(content), current_url

        raise ValueError("Unable to reach the webpage.")

    except requests.exceptions.Timeout:
        raise ValueError("The website took too long to respond.")

    except requests.exceptions.RequestException:
        raise ValueError("Unable to access this webpage.")

    finally:
        session.close()


def extract_field(text, keywords):
    """Find a useful line containing one of the supplied keywords."""

    for line in text.splitlines():
        cleaned = line.strip()

        if len(cleaned) > 250:
            continue

        if any(keyword in cleaned.lower() for keyword in keywords):
            return cleaned

    return "Not found on webpage"


def analyze_certification_url(url):
    """Extract certification information from a public webpage."""

    html, final_url = fetch_webpage(url)

    soup = BeautifulSoup(html, "html.parser")

    # Remove non-content elements
    for element in soup([
        "script",
        "style",
        "noscript",
        "svg",
        "iframe",
        "nav",
        "footer"
    ]):
        element.decompose()

    title = ""

    if soup.title:
        title = soup.title.get_text(" ", strip=True)

    if not title:
        heading = soup.find("h1")

        if heading:
            title = heading.get_text(" ", strip=True)

    if not title:
        title = "Certification title not found"

    description = ""

    meta_description = soup.find(
        "meta",
        attrs={"name": re.compile("^description$", re.I)}
    )

    if meta_description:
        description = meta_description.get("content", "").strip()

    if not description:
        og_description = soup.find(
            "meta",
            attrs={"property": "og:description"}
        )

        if og_description:
            description = og_description.get("content", "").strip()

    if not description:
        description = "Description not found on webpage."

    page_text = soup.get_text("\n", strip=True)

    # Clean and limit extracted text
    lines = [
        re.sub(r"\s+", " ", line).strip()
        for line in page_text.splitlines()
    ]

    lines = [
        line for line in lines
        if line and len(line) > 2
    ]

    clean_text = "\n".join(lines)[:12000]

    parsed = urlparse(final_url)
    provider = parsed.hostname or "Unknown provider"

    return {
        "title": title[:255],
        "provider": provider,
        "description": description[:2000],
        "eligibility": extract_field(
            clean_text,
            ["eligibility", "prerequisite", "who can apply", "requirements"]
        ),
        "estimated_duration": extract_field(
            clean_text,
            ["duration", "hours to complete", "weeks to complete", "self-paced"]
        ),
        "cost_information": extract_field(
            clean_text,
            ["price", "pricing", "exam fee", "cost", "free"]
        ),
        "official_url": final_url,
        "extracted_text": clean_text
    }
