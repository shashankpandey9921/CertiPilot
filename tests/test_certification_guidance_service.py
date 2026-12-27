
import pytest
from unittest.mock import patch

from app.services.certification_guidance_service import (
    get_certification_guidance,
    explain_certification_requirements,
    compare_certifications,
)


@patch("app.services.certification_guidance_service.generate_ai_response")
def test_get_certification_guidance(mock_ai):
    mock_ai.return_value = "Suggested learning path for Data Science."

    result = get_certification_guidance(
        "Data Scientist",
        "Beginner",
        "Python and Machine Learning"
    )

    assert "learning path" in result.lower()
    mock_ai.assert_called_once()


def test_empty_career_goal():
    with pytest.raises(ValueError):
        get_certification_guidance("")


def test_invalid_skill_level():
    with pytest.raises(ValueError):
        get_certification_guidance(
            "Data Scientist",
            "Expert"
        )


def test_long_career_goal():
    with pytest.raises(ValueError):
        get_certification_guidance("A" * 501)


def test_invalid_interests_type():
    with pytest.raises(ValueError):
        get_certification_guidance(
            "Data Scientist",
            interests=123
        )


def test_long_interests():
    with pytest.raises(ValueError):
        get_certification_guidance(
            "Data Scientist",
            interests="A" * 1001
        )


@patch("app.services.certification_guidance_service.generate_ai_response")
def test_explain_certification_requirements(mock_ai):
    mock_ai.return_value = "This certification covers Python."

    result = explain_certification_requirements(
        "Python Certification",
        "Covers Python fundamentals and programming."
    )

    assert "Python" in result
    mock_ai.assert_called_once()


def test_empty_certification_name():
    with pytest.raises(ValueError):
        explain_certification_requirements(
            "",
            "Certification information"
        )


def test_empty_certification_information():
    with pytest.raises(ValueError):
        explain_certification_requirements(
            "Python Certification",
            ""
        )


def test_invalid_certification_information_type():
    with pytest.raises(ValueError):
        explain_certification_requirements(
            "Python Certification",
            123
        )


def test_long_certification_information():
    with pytest.raises(ValueError):
        explain_certification_requirements(
            "Python Certification",
            "A" * 10001
        )


@patch("app.services.certification_guidance_service.generate_ai_response")
def test_compare_certifications(mock_ai):
    mock_ai.return_value = "Certification comparison."

    result = compare_certifications(
        "Python Fundamentals",
        "Advanced Python Programming"
    )

    assert "comparison" in result.lower()
    mock_ai.assert_called_once()


def test_empty_first_certification():
    with pytest.raises(ValueError):
        compare_certifications(
            "",
            "Advanced Python"
        )


def test_empty_second_certification():
    with pytest.raises(ValueError):
        compare_certifications(
            "Python Fundamentals",
            ""
        )


def test_long_first_certification():
    with pytest.raises(ValueError):
        compare_certifications(
            "A" * 10001,
            "Advanced Python"
        )


def test_long_second_certification():
    with pytest.raises(ValueError):
        compare_certifications(
            "Python Fundamentals",
            "A" * 10001
        )
