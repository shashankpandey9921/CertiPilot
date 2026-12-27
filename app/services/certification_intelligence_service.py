
import re
from urllib.parse import urlparse


def classify_information(value):
    """Classify whether information was found on the source page."""

    if not isinstance(value, str) or not value.strip():
        return "not_found"

    if value.strip().lower() in {
        "not found on webpage",
        "not found",
        "unknown",
    }:
        return "not_found"

    return "found_on_source"


def identify_issuer(text):
    """Extract an explicitly stated issuer name."""

    if not isinstance(text, str):
        return None

    patterns = [
        r"offered by\s+([A-Z][A-Za-z0-9&' -]{1,79})(?=[.,;:\n]|$)",
        r"issued by\s+([A-Z][A-Za-z0-9&' -]{1,79})(?=[.,;:\n]|$)",
        r"provided by\s+([A-Z][A-Za-z0-9&' -]{1,79})(?=[.,;:\n]|$)",
        r"certification from\s+([A-Z][A-Za-z0-9&' -]{1,79})(?=[.,;:\n]|$)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return match.group(1).strip()[:150]

    return None


def classify_cost(cost_information):
    """Classify cost wording without assuming a credential is free."""

    if not isinstance(cost_information, str) or not cost_information.strip():
        return "not_disclosed"

    text = cost_information.strip().lower()

    if text in {"not found", "not found on webpage", "unknown"}:
        return "not_disclosed"

    if any(term in text for term in [
        "exam fee",
        "exam cost",
        "paid",
        "subscription",
        "price",
        "pricing",
    ]):
        return "fee_or_payment_mentioned"

    if "free" in text:
        return "free_mentioned_verify_conditions"

    return "unclear"


def identify_credential_type(text):
    """Identify credential wording explicitly present in the source."""

    if not isinstance(text, str):
        return "not_found"

    text = text.lower()

    if "professional certificate" in text:
        return "Professional certificate"

    if "digital badge" in text:
        return "Digital badge"

    if "certificate of completion" in text:
        return "Certificate of completion"

    if "certification exam" in text or "certification" in text:
        return "Certification"

    return "not_found"


def build_certification_intelligence(analysis):
    """Build a structured report without claiming independent verification."""

    if not isinstance(analysis, dict):
        raise ValueError("Analysis must be a dictionary.")

    title = analysis.get("title", "")
    provider = analysis.get("provider", "")
    description = analysis.get("description", "")
    eligibility = analysis.get("eligibility", "")
    duration = analysis.get("estimated_duration", "")
    cost = analysis.get("cost_information", "")
    source_url = analysis.get("official_url", "")
    extracted_text = analysis.get("extracted_text", "")

    if not isinstance(source_url, str):
        raise ValueError("Source URL must be a string.")

    parsed_url = urlparse(source_url)

    if (
        parsed_url.scheme not in {"http", "https"}
        or not parsed_url.hostname
        or parsed_url.username
        or parsed_url.password
    ):
        raise ValueError("Invalid source URL.")

    issuer = identify_issuer(extracted_text)

    return {
        "title": title or "Not found",
        "platform": provider or "Not identified",
        "issuer": issuer or "Not identified",
        "description": description or "Not found",
        "eligibility": eligibility or "Not found",
        "estimated_duration": duration or "Not found",
        "cost_information": cost or "Not found",
        "cost_classification": classify_cost(cost),
        "credential_type": identify_credential_type(extracted_text),
        "source_url": source_url,
        "field_status": {
            "title": classify_information(title),
            "description": classify_information(description),
            "eligibility": classify_information(eligibility),
            "duration": classify_information(duration),
            "cost": classify_information(cost),
        },
        "verification_status": "not_independently_verified",
    }
