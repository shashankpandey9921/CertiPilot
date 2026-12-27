
import pytest

from app.services.certification_intelligence_service import (
    classify_information,
    identify_issuer,
    classify_cost,
    identify_credential_type,
    build_certification_intelligence,
)


def test_identify_issuer():
    text = "This professional certificate is offered by Google."
    assert identify_issuer(text) == "Google"


def test_missing_issuer():
    assert identify_issuer("Learn data science online.") is None


def test_classify_free_cost():
    assert classify_cost("Free enrollment available") == (
        "free_mentioned_verify_conditions"
    )


def test_classify_paid_cost():
    assert classify_cost("Exam fee applies") == (
        "fee_or_payment_mentioned"
    )


def test_classify_missing_cost():
    assert classify_cost("Not found on webpage") == "not_disclosed"


def test_identify_credential():
    assert identify_credential_type(
        "Earn a Professional Certificate"
    ) == "Professional certificate"


def test_missing_information():
    assert classify_information("Not found") == "not_found"


def test_found_information():
    assert classify_information("Six months") == "found_on_source"


def test_build_intelligence_report():
    analysis = {
        "title": "Google Data Analytics",
        "provider": "coursera.org",
        "description": "Learn data analytics.",
        "eligibility": "No experience required.",
        "estimated_duration": "Six months",
        "cost_information": "Subscription required",
        "official_url": "https://www.coursera.org/example",
        "extracted_text": "Offered by Google. Professional Certificate",
    }

    result = build_certification_intelligence(analysis)

    assert result["title"] == "Google Data Analytics"
    assert result["issuer"] == "Google"
    assert result["platform"] == "coursera.org"
    assert result["verification_status"] == "not_independently_verified"
    assert result["field_status"]["eligibility"] == "found_on_source"


def test_invalid_source_url():
    analysis = {
        "official_url": "javascript:alert(1)",
    }

    with pytest.raises(ValueError):
        build_certification_intelligence(analysis)

