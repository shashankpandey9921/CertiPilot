
import json
import pytest
from unittest.mock import patch

from app.services.study_planner_service import (
    generate_study_schedule,
    _validate_study_schedule
)


def sample_schedule():
    return {
        "title": "Python 2-Day Study Plan",
        "subject": "Python",
        "duration_days": 2,
        "daily_study_hours": 2,
        "skill_level": "Beginner",
        "days": [
            {
                "day": 1,
                "topic": "Python Basics",
                "learning_objectives": [
                    "Understand variables",
                    "Understand data types"
                ],
                "activities": [
                    "Study variables",
                    "Practice simple programs"
                ],
                "revision_task": "Review variables and data types",
                "checkpoint": "Write a small Python program"
            },
            {
                "day": 2,
                "topic": "Python Conditions",
                "learning_objectives": [
                    "Understand if statements"
                ],
                "activities": [
                    "Study conditional statements",
                    "Solve practice problems"
                ],
                "revision_task": "Review conditional statements",
                "checkpoint": "Solve five basic exercises"
            }
        ],
        "final_recommendations": [
            "Practice daily",
            "Revise previous topics"
        ]
    }


def test_generate_study_schedule_success():
    schedule = sample_schedule()

    with patch(
        "app.services.study_planner_service.generate_ai_response",
        return_value=json.dumps(schedule)
    ):
        result = generate_study_schedule(
            "Python",
            duration_days=2,
            daily_study_hours=2,
            skill_level="Beginner"
        )

    assert len(result["days"]) == 2
    assert result["subject"] == "Python"
    assert result["duration_days"] == 2


@pytest.mark.parametrize("subject", ["", "   ", None, 123])
def test_invalid_subject(subject):
    with pytest.raises(ValueError):
        generate_study_schedule(subject)


def test_subject_too_long():
    with pytest.raises(ValueError):
        generate_study_schedule("P" * 301)


@pytest.mark.parametrize(
    "duration",
    [0, 91, -1, True, 2.5, "7"]
)
def test_invalid_duration(duration):
    with pytest.raises(ValueError):
        generate_study_schedule("Python", duration_days=duration)


@pytest.mark.parametrize(
    "hours",
    [0, 0.25, 13, -1, True, "2"]
)
def test_invalid_daily_hours(hours):
    with pytest.raises(ValueError):
        generate_study_schedule(
            "Python",
            daily_study_hours=hours
        )


def test_invalid_skill_level():
    with pytest.raises(ValueError):
        generate_study_schedule(
            "Python",
            skill_level="Expert"
        )


def test_invalid_learning_goal_type():
    with pytest.raises(ValueError):
        generate_study_schedule(
            "Python",
            learning_goal=123
        )


def test_learning_goal_too_long():
    with pytest.raises(ValueError):
        generate_study_schedule(
            "Python",
            learning_goal="G" * 1001
        )


def test_empty_ai_response():
    with pytest.raises(ValueError):
        _validate_study_schedule(
            "",
            "Python",
            2,
            2,
            "Beginner"
        )


def test_invalid_json():
    with pytest.raises(ValueError):
        _validate_study_schedule(
            "Not JSON",
            "Python",
            2,
            2,
            "Beginner"
        )


def test_incorrect_number_of_days():
    schedule = sample_schedule()
    schedule["days"].pop()

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_non_sequential_day_numbers():
    schedule = sample_schedule()
    schedule["days"][1]["day"] = 5

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_invalid_day_structure():
    schedule = sample_schedule()
    schedule["days"][0] = "Invalid day"

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_missing_topic():
    schedule = sample_schedule()
    schedule["days"][0]["topic"] = ""

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_invalid_learning_objectives():
    schedule = sample_schedule()
    schedule["days"][0]["learning_objectives"] = []

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_invalid_activities():
    schedule = sample_schedule()
    schedule["days"][0]["activities"] = [""]

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_missing_revision_task():
    schedule = sample_schedule()
    schedule["days"][0]["revision_task"] = ""

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_missing_checkpoint():
    schedule = sample_schedule()
    schedule["days"][0]["checkpoint"] = ""

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_invalid_recommendations():
    schedule = sample_schedule()
    schedule["final_recommendations"] = "Practice daily"

    with pytest.raises(ValueError):
        _validate_study_schedule(
            json.dumps(schedule),
            "Python",
            2,
            2,
            "Beginner"
        )


def test_valid_schedule_metadata_is_normalized():
    schedule = sample_schedule()

    result = _validate_study_schedule(
        json.dumps(schedule),
        "Data Science",
        2,
        3,
        "Intermediate"
    )

    assert result["subject"] == "Data Science"
    assert result["daily_study_hours"] == 3
    assert result["skill_level"] == "Intermediate"

