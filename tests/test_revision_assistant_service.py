
import json
import pytest
from unittest.mock import patch

from app.services.revision_assistant_service import (
    generate_revision_material,
    _validate_revision_material
)


def sample_material():
    return {
        "title": "Python Revision",
        "topic": "Python",
        "skill_level": "Beginner",
        "key_concepts": [
            {
                "concept": "Variables",
                "explanation": "Variables store data values."
            }
        ],
        "important_points": [
            "Python is dynamically typed."
        ],
        "common_mistakes": [
            "Using an undefined variable."
        ],
        "examples": [
            {
                "title": "Variable example",
                "problem": "Store the number 10.",
                "solution": "Use number = 10."
            }
        ],
        "practice_questions": [
            {
                "question": "Which keyword defines a function?",
                "answer": "def"
            }
        ],
        "revision_checklist": [
            "Review variables",
            "Practice data types"
        ]
    }


def validate(material, examples=True, questions=True):
    return _validate_revision_material(
        json.dumps(material),
        "Python",
        "Beginner",
        examples,
        questions
    )


def test_generate_revision_material_success():
    material = sample_material()

    with patch(
        "app.services.revision_assistant_service.generate_ai_response",
        return_value=json.dumps(material)
    ):
        result = generate_revision_material("Python")

    assert result["topic"] == "Python"
    assert result["skill_level"] == "Beginner"
    assert len(result["key_concepts"]) == 1


@pytest.mark.parametrize("topic", ["", "   ", None, 123])
def test_invalid_topic(topic):
    with pytest.raises(ValueError):
        generate_revision_material(topic)


def test_topic_too_long():
    with pytest.raises(ValueError):
        generate_revision_material("P" * 301)


def test_invalid_skill_level():
    with pytest.raises(ValueError):
        generate_revision_material("Python", skill_level="Expert")


@pytest.mark.parametrize("value", ["yes", 1, None])
def test_invalid_include_examples(value):
    with pytest.raises(ValueError):
        generate_revision_material(
            "Python",
            include_examples=value
        )


@pytest.mark.parametrize("value", ["yes", 1, None])
def test_invalid_include_practice_questions(value):
    with pytest.raises(ValueError):
        generate_revision_material(
            "Python",
            include_practice_questions=value
        )


def test_empty_ai_response():
    with pytest.raises(ValueError):
        validate_response = _validate_revision_material(
            "",
            "Python",
            "Beginner",
            True,
            True
        )


def test_invalid_json_response():
    with pytest.raises(ValueError):
        _validate_revision_material(
            "Not JSON",
            "Python",
            "Beginner",
            True,
            True
        )


def test_invalid_material_structure():
    with pytest.raises(ValueError):
        _validate_revision_material(
            "[]",
            "Python",
            "Beginner",
            True,
            True
        )


def test_missing_title():
    material = sample_material()
    material["title"] = ""

    with pytest.raises(ValueError):
        validate(material)


def test_missing_key_concepts():
    material = sample_material()
    material["key_concepts"] = []

    with pytest.raises(ValueError):
        validate(material)


def test_invalid_key_concept():
    material = sample_material()
    material["key_concepts"] = [{"concept": "Variables"}]

    with pytest.raises(ValueError):
        validate(material)


def test_invalid_important_points():
    material = sample_material()
    material["important_points"] = []

    with pytest.raises(ValueError):
        validate(material)


def test_invalid_common_mistakes():
    material = sample_material()
    material["common_mistakes"] = [""]

    with pytest.raises(ValueError):
        validate(material)


def test_invalid_revision_checklist():
    material = sample_material()
    material["revision_checklist"] = [""]

    with pytest.raises(ValueError):
        validate(material)


def test_invalid_examples():
    material = sample_material()
    material["examples"] = [{"title": "Example"}]

    with pytest.raises(ValueError):
        validate(material)


def test_invalid_practice_questions():
    material = sample_material()
    material["practice_questions"] = [{"question": "Question"}]

    with pytest.raises(ValueError):
        validate(material)


def test_examples_disabled():
    material = sample_material()
    material["examples"] = []

    result = validate(material, examples=False)

    assert result["examples"] == []


def test_examples_must_be_empty_when_disabled():
    material = sample_material()

    with pytest.raises(ValueError):
        validate(material, examples=False)


def test_questions_disabled():
    material = sample_material()
    material["practice_questions"] = []

    result = validate(material, questions=False)

    assert result["practice_questions"] == []


def test_questions_must_be_empty_when_disabled():
    material = sample_material()

    with pytest.raises(ValueError):
        validate(material, questions=False)


def test_metadata_is_normalized():
    material = sample_material()

    result = _validate_revision_material(
        json.dumps(material),
        "SQL",
        "Intermediate",
        True,
        True
    )

    assert result["topic"] == "SQL"
    assert result["skill_level"] == "Intermediate"

