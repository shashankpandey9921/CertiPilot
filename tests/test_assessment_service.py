import pytest
from unittest.mock import patch

from app.services.assessment_service import (
    generate_assessment,
    evaluate_assessment,
    _validate_assessment
)


def sample_assessment():
    return {
        "title": "Python Assessment",
        "topic": "Python",
        "difficulty": "Easy",
        "questions": [
            {
                "question": "Which keyword defines a function?",
                "options": {
                    "A": "def",
                    "B": "class",
                    "C": "return",
                    "D": "import"
                },
                "correct_answer": "A",
                "explanation": "The def keyword defines a function."
            },
            {
                "question": "Which type stores True or False?",
                "options": {
                    "A": "int",
                    "B": "str",
                    "C": "bool",
                    "D": "list"
                },
                "correct_answer": "C",
                "explanation": "The bool type stores Boolean values."
            }
        ]
    }


def test_generate_assessment_success():
    assessment = sample_assessment()

    with patch(
        "app.services.assessment_service.generate_ai_response",
        return_value=__import__("json").dumps(assessment)
    ):
        result = generate_assessment(
            "Python",
            number_of_questions=2,
            difficulty="Easy"
        )

    assert len(result["questions"]) == 2
    assert result["topic"] == "Python"
    assert result["difficulty"] == "Easy"


@pytest.mark.parametrize(
    "topic",
    ["", "   ", None, 123]
)
def test_invalid_topic(topic):
    with pytest.raises(ValueError):
        generate_assessment(topic)


def test_topic_too_long():
    with pytest.raises(ValueError):
        generate_assessment("P" * 301)


@pytest.mark.parametrize(
    "count",
    [0, 21, -1, True, 2.5, "5"]
)
def test_invalid_question_count(count):
    with pytest.raises(ValueError):
        generate_assessment("Python", count)


def test_invalid_difficulty():
    with pytest.raises(ValueError):
        generate_assessment("Python", 5, "Extreme")


def test_empty_ai_response():
    with pytest.raises(ValueError):
        _validate_assessment("", "Python", 2, "Easy")


def test_invalid_json_response():
    with pytest.raises(ValueError):
        _validate_assessment(
            "This is not JSON",
            "Python",
            2,
            "Easy"
        )


def test_wrong_question_count():
    assessment = sample_assessment()

    with pytest.raises(ValueError):
        _validate_assessment(
            __import__("json").dumps(assessment),
            "Python",
            5,
            "Easy"
        )


def test_invalid_question_structure():
    assessment = sample_assessment()
    assessment["questions"][0] = "Invalid question"

    with pytest.raises(ValueError):
        _validate_assessment(
            __import__("json").dumps(assessment),
            "Python",
            2,
            "Easy"
        )


def test_missing_question_text():
    assessment = sample_assessment()
    assessment["questions"][0]["question"] = ""

    with pytest.raises(ValueError):
        _validate_assessment(
            __import__("json").dumps(assessment),
            "Python",
            2,
            "Easy"
        )


def test_invalid_options():
    assessment = sample_assessment()
    assessment["questions"][0]["options"] = {"A": "Only one option"}

    with pytest.raises(ValueError):
        _validate_assessment(
            __import__("json").dumps(assessment),
            "Python",
            2,
            "Easy"
        )


def test_duplicate_options():
    assessment = sample_assessment()
    assessment["questions"][0]["options"] = {
        "A": "Same",
        "B": "Same",
        "C": "Different",
        "D": "Another"
    }

    with pytest.raises(ValueError):
        _validate_assessment(
            __import__("json").dumps(assessment),
            "Python",
            2,
            "Easy"
        )


def test_invalid_correct_answer():
    assessment = sample_assessment()
    assessment["questions"][0]["correct_answer"] = "E"

    with pytest.raises(ValueError):
        _validate_assessment(
            __import__("json").dumps(assessment),
            "Python",
            2,
            "Easy"
        )


def test_missing_explanation():
    assessment = sample_assessment()
    assessment["questions"][0]["explanation"] = ""

    with pytest.raises(ValueError):
        _validate_assessment(
            __import__("json").dumps(assessment),
            "Python",
            2,
            "Easy"
        )


def test_evaluate_all_correct():
    result = evaluate_assessment(
        sample_assessment(),
        {"1": "A", "2": "C"}
    )

    assert result["correct_answers"] == 2
    assert result["incorrect_answers"] == 0
    assert result["score_percentage"] == 100


def test_evaluate_partial_score():
    result = evaluate_assessment(
        sample_assessment(),
        {"1": "A", "2": "B"}
    )

    assert result["correct_answers"] == 1
    assert result["incorrect_answers"] == 1
    assert result["score_percentage"] == 50


def test_evaluate_all_wrong():
    result = evaluate_assessment(
        sample_assessment(),
        {"1": "D", "2": "B"}
    )

    assert result["correct_answers"] == 0
    assert result["score_percentage"] == 0


def test_invalid_assessment_for_evaluation():
    with pytest.raises(ValueError):
        evaluate_assessment({}, {"1": "A"})


def test_invalid_student_answers():
    with pytest.raises(ValueError):
        evaluate_assessment(sample_assessment(), "A")