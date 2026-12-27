
import pytest
from unittest.mock import patch, Mock

from app.services.ai_assistant_service import (
    generate_ai_response,
    explain_concept,
    generate_study_plan,
    generate_revision_notes,
    generate_practice_quiz,
    answer_learning_question,
)


@patch("app.services.ai_assistant_service.requests.post")
def test_generate_ai_response_success(mock_post):
    mock_post.return_value = Mock(
        status_code=200,
        json=lambda: {
            "message": {
                "content": "Python is a programming language."
            }
        }
    )
    mock_post.return_value.raise_for_status.return_value = None

    result = generate_ai_response("Explain Python")

    assert result == "Python is a programming language."


def test_empty_prompt_rejected():
    with pytest.raises(ValueError):
        generate_ai_response("")


def test_whitespace_prompt_rejected():
    with pytest.raises(ValueError):
        generate_ai_response("   ")


def test_long_prompt_rejected():
    with pytest.raises(ValueError):
        generate_ai_response("A" * 10001)


def test_invalid_context_rejected():
    with pytest.raises(ValueError):
        generate_ai_response("Explain Python", context=123)


def test_long_context_rejected():
    with pytest.raises(ValueError):
        generate_ai_response("Explain Python", context="A" * 12001)


def test_invalid_temperature_rejected():
    with pytest.raises(ValueError):
        generate_ai_response("Explain Python", temperature=2)


def test_invalid_max_tokens_rejected():
    with pytest.raises(ValueError):
        generate_ai_response("Explain Python", max_tokens=50)


@patch("app.services.ai_assistant_service.requests.post")
def test_ollama_connection_error(mock_post):
    import requests

    mock_post.side_effect = requests.exceptions.ConnectionError()

    with pytest.raises(RuntimeError, match="Cannot connect to Ollama"):
        generate_ai_response("Explain Python")


@patch("app.services.ai_assistant_service.requests.post")
def test_ollama_timeout(mock_post):
    import requests

    mock_post.side_effect = requests.exceptions.Timeout()

    with pytest.raises(RuntimeError, match="timed out"):
        generate_ai_response("Explain Python")


@patch("app.services.ai_assistant_service.requests.post")
def test_empty_ai_response(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": ""
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    with pytest.raises(RuntimeError, match="empty response"):
        generate_ai_response("Explain Python")


@patch("app.services.ai_assistant_service.requests.post")
def test_explain_concept(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": "Machine learning allows computers to learn."
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    result = explain_concept("Machine Learning")

    assert "Machine learning" in result


def test_generate_practice_quiz_invalid_count():
    with pytest.raises(ValueError):
        generate_practice_quiz("Python", 0)

    with pytest.raises(ValueError):
        generate_practice_quiz("Python", 21)


def test_generate_practice_quiz_invalid_type():
    with pytest.raises(ValueError):
        generate_practice_quiz("Python", 2.5)


def test_generate_practice_quiz_boolean_count():
    with pytest.raises(ValueError):
        generate_practice_quiz("Python", True)


@patch("app.services.ai_assistant_service.requests.post")
def test_study_plan_generation(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": "A 7-day Python study plan."
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    result = generate_study_plan(
        "Python",
        "7 days",
        "Beginner"
    )

    assert "study plan" in result.lower()


@patch("app.services.ai_assistant_service.requests.post")
def test_revision_notes_generation(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": "Python revision notes."
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    result = generate_revision_notes("Python")

    assert "revision notes" in result.lower()


@patch("app.services.ai_assistant_service.requests.post")
def test_learning_question(mock_post):
    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": "A Python function is reusable code."
        }
    }
    mock_response.raise_for_status.return_value = None
    mock_post.return_value = mock_response

    result = answer_learning_question(
        "What is a Python function?",
        "Functions are reusable blocks of code."
    )

    assert "function" in result.lower()

