
import json
import pytest
from unittest.mock import patch

from app.services.progress_analyzer_service import (
    analyze_learning_progress,
    _validate_progress_analysis
)


def sample_records():
    return [
        {
            "title": "Python Programming",
            "status": "Completed",
            "progress_percentage": 100
        },
        {
            "title": "SQL",
            "status": "In Progress",
            "progress_percentage": 60
        },
        {
            "title": "Machine Learning",
            "status": "Pending",
            "progress_percentage": 0
        }
    ]


def sample_analysis():
    return {
        "overall_assessment": "Your learning progress is developing well.",
        "strengths": ["Python fundamentals completed"],
        "areas_to_improve": ["Continue SQL practice"],
        "revision_topics": ["SQL joins"],
        "recommended_next_steps": ["Continue SQL lessons"],
        "weekly_recommendations": ["Practice SQL regularly"]
    }


def test_analyze_learning_progress_success():
    analysis = sample_analysis()

    with patch(
        "app.services.progress_analyzer_service.generate_ai_response",
        return_value=json.dumps(analysis)
    ):
        result = analyze_learning_progress(
            sample_records(),
            [{"topic": "Python", "score_percentage": 85}],
            "Become a data scientist"
        )

    assert result["summary"]["total_certifications"] == 3
    assert result["summary"]["completed"] == 1
    assert result["summary"]["in_progress"] == 1
    assert result["summary"]["pending"] == 1
    assert result["summary"]["average_progress"] == 53.33
    assert result["analysis"]["overall_assessment"]


def test_empty_learning_records():
    with pytest.raises(ValueError):
        analyze_learning_progress([])


def test_invalid_learning_records_type():
    with pytest.raises(ValueError):
        analyze_learning_progress("invalid")


def test_too_many_learning_records():
    records = sample_records() * 34

    with pytest.raises(ValueError):
        analyze_learning_progress(records)


def test_invalid_record_structure():
    with pytest.raises(ValueError):
        analyze_learning_progress(["invalid"])


def test_missing_record_title():
    records = sample_records()
    records[0]["title"] = ""

    with pytest.raises(ValueError):
        analyze_learning_progress(records)


def test_invalid_record_status():
    records = sample_records()
    records[0]["status"] = "Unknown"

    with pytest.raises(ValueError):
        analyze_learning_progress(records)


@pytest.mark.parametrize(
    "progress",
    [-1, 101, True, "50", None]
)
def test_invalid_progress_percentage(progress):
    records = sample_records()
    records[0]["progress_percentage"] = progress

    with pytest.raises(ValueError):
        analyze_learning_progress(records)


def test_completed_record_requires_100_percent():
    records = sample_records()
    records[0]["progress_percentage"] = 90

    with pytest.raises(ValueError):
        analyze_learning_progress(records)


def test_none_assessment_results():
    analysis = sample_analysis()

    with patch(
        "app.services.progress_analyzer_service.generate_ai_response",
        return_value=json.dumps(analysis)
    ):
        result = analyze_learning_progress(
            sample_records(),
            assessment_results=None
        )

    assert result["summary"]["total_certifications"] == 3


def test_invalid_assessment_results_type():
    with pytest.raises(ValueError):
        analyze_learning_progress(
            sample_records(),
            assessment_results="invalid"
        )


def test_too_many_assessment_results():
    results = [
        {"topic": "Python", "score_percentage": 80}
        for _ in range(101)
    ]

    with pytest.raises(ValueError):
        analyze_learning_progress(
            sample_records(),
            assessment_results=results
        )


def test_invalid_assessment_structure():
    with pytest.raises(ValueError):
        analyze_learning_progress(
            sample_records(),
            assessment_results=["invalid"]
        )


def test_missing_assessment_topic():
    with pytest.raises(ValueError):
        analyze_learning_progress(
            sample_records(),
            assessment_results=[
                {"topic": "", "score_percentage": 80}
            ]
        )


@pytest.mark.parametrize(
    "score",
    [-1, 101, True, "80", None]
)
def test_invalid_assessment_score(score):
    with pytest.raises(ValueError):
        analyze_learning_progress(
            sample_records(),
            assessment_results=[
                {"topic": "Python", "score_percentage": score}
            ]
        )


def test_invalid_learning_goal_type():
    with pytest.raises(ValueError):
        analyze_learning_progress(
            sample_records(),
            learning_goal=123
        )


def test_learning_goal_too_long():
    with pytest.raises(ValueError):
        analyze_learning_progress(
            sample_records(),
            learning_goal="G" * 1001
        )


def test_empty_ai_response():
    with pytest.raises(ValueError):
        _validate_progress_analysis("")


def test_invalid_ai_json():
    with pytest.raises(ValueError):
        _validate_progress_analysis("Not JSON")


def test_invalid_analysis_structure():
    with pytest.raises(ValueError):
        _validate_progress_analysis("[]")


def test_missing_overall_assessment():
    analysis = sample_analysis()
    analysis["overall_assessment"] = ""

    with pytest.raises(ValueError):
        _validate_progress_analysis(json.dumps(analysis))


@pytest.mark.parametrize(
    "field",
    [
        "strengths",
        "areas_to_improve",
        "revision_topics",
        "recommended_next_steps",
        "weekly_recommendations"
    ]
)
def test_invalid_analysis_list_fields(field):
    analysis = sample_analysis()
    analysis[field] = "Invalid"

    with pytest.raises(ValueError):
        _validate_progress_analysis(json.dumps(analysis))


def test_empty_items_in_analysis_lists():
    analysis = sample_analysis()
    analysis["strengths"] = [""]

    with pytest.raises(ValueError):
        _validate_progress_analysis(json.dumps(analysis))


def test_valid_progress_analysis():
    result = _validate_progress_analysis(
        json.dumps(sample_analysis())
    )

    assert result["overall_assessment"]
    assert isinstance(result["strengths"], list)
