
import json

from app.services.ai_assistant_service import generate_ai_response


VALID_STATUSES = {"Pending", "In Progress", "Completed"}


def analyze_learning_progress(
    learning_records: list,
    assessment_results: list = None,
    learning_goal: str = ""
) -> dict:
    """Analyze learning records and generate personalized recommendations."""

    if not isinstance(learning_records, list):
        raise ValueError("Learning records must be a list.")

    if not learning_records:
        raise ValueError("No learning records available.")

    if len(learning_records) > 100:
        raise ValueError("Too many learning records.")

    if assessment_results is None:
        assessment_results = []

    if not isinstance(assessment_results, list):
        raise ValueError("Assessment results must be a list.")

    if len(assessment_results) > 100:
        raise ValueError("Too many assessment results.")

    if not isinstance(learning_goal, str):
        raise ValueError("Learning goal must be text.")

    if len(learning_goal) > 1000:
        raise ValueError("Learning goal is too long.")

    normalized_records = []

    for index, record in enumerate(learning_records, start=1):

        if not isinstance(record, dict):
            raise ValueError(f"Learning record {index} is invalid.")

        title = record.get("title")
        status = record.get("status")
        progress = record.get("progress_percentage")

        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Learning record {index} has no title.")

        if status not in VALID_STATUSES:
            raise ValueError(f"Learning record {index} has invalid status.")

        if (
            not isinstance(progress, (int, float))
            or isinstance(progress, bool)
            or not 0 <= progress <= 100
        ):
            raise ValueError(
                f"Learning record {index} has invalid progress."
            )

        if status == "Completed" and progress != 100:
            raise ValueError(
                f"Completed record {index} must have 100% progress."
            )

        normalized_records.append({
            "title": title.strip(),
            "status": status,
            "progress_percentage": progress
        })

    normalized_assessments = []

    for index, result in enumerate(assessment_results, start=1):

        if not isinstance(result, dict):
            raise ValueError(f"Assessment result {index} is invalid.")

        topic = result.get("topic")
        score = result.get("score_percentage")

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError(
                f"Assessment result {index} has no topic."
            )

        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not 0 <= score <= 100
        ):
            raise ValueError(
                f"Assessment result {index} has an invalid score."
            )

        normalized_assessments.append({
            "topic": topic.strip(),
            "score_percentage": score
        })

    completed = sum(
        record["status"] == "Completed"
        for record in normalized_records
    )

    in_progress = sum(
        record["status"] == "In Progress"
        for record in normalized_records
    )

    pending = sum(
        record["status"] == "Pending"
        for record in normalized_records
    )

    average_progress = round(
        sum(
            record["progress_percentage"]
            for record in normalized_records
        ) / len(normalized_records),
        2
    )

    summary = {
        "total_certifications": len(normalized_records),
        "completed": completed,
        "in_progress": in_progress,
        "pending": pending,
        "average_progress": average_progress
    }

    prompt = f"""
Act as an educational learning progress analyst.

Analyze the following student learning information.

Learning records:
{json.dumps(normalized_records, ensure_ascii=False)}

Assessment results:
{json.dumps(normalized_assessments, ensure_ascii=False)}

Learning goal:
{learning_goal or "Improve overall learning progress."}

Calculated progress summary:
{json.dumps(summary)}

Return ONLY valid JSON in this structure:

{{
    "overall_assessment": "Short progress assessment",
    "strengths": [
        "Strength 1"
    ],
    "areas_to_improve": [
        "Area 1"
    ],
    "revision_topics": [
        "Topic 1"
    ],
    "recommended_next_steps": [
        "Step 1"
    ],
    "weekly_recommendations": [
        "Recommendation 1"
    ]
}}

Rules:
- Base recommendations only on the supplied information.
- Use assessment scores to identify topics that may need revision.
- A low score does not prove a student lacks ability.
- Do not invent assessment results or completed activities.
- Keep recommendations practical and supportive.
- Do not guarantee certification or employment outcomes.
- Return valid JSON only.
"""

    response = generate_ai_response(
        prompt=prompt,
        temperature=0.3,
        max_tokens=1500
    )

    recommendations = _validate_progress_analysis(response)

    return {
        "summary": summary,
        "analysis": recommendations
    }


def _validate_progress_analysis(response: str) -> dict:
    """Validate the AI-generated progress analysis."""

    if not isinstance(response, str) or not response.strip():
        raise ValueError("AI returned an empty progress analysis.")

    try:
        analysis = json.loads(response)
    except json.JSONDecodeError as exc:
        raise ValueError("AI returned invalid progress JSON.") from exc

    if not isinstance(analysis, dict):
        raise ValueError("Progress analysis must be a JSON object.")

    text_fields = ["overall_assessment"]

    list_fields = [
        "strengths",
        "areas_to_improve",
        "revision_topics",
        "recommended_next_steps",
        "weekly_recommendations"
    ]

    for field in text_fields:
        value = analysis.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid progress analysis field: {field}.")

    for field in list_fields:
        value = analysis.get(field)

        if (
            not isinstance(value, list)
            or not all(
                isinstance(item, str) and item.strip()
                for item in value
            )
        ):
            raise ValueError(f"Invalid progress analysis field: {field}.")

    return analysis
