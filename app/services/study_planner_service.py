
from app.services.ai_assistant_service import generate_ai_response


VALID_SKILL_LEVELS = {"Beginner", "Intermediate", "Advanced"}


def generate_study_schedule(
    subject: str,
    duration_days: int = 7,
    daily_study_hours: float = 2,
    skill_level: str = "Beginner",
    learning_goal: str = ""
) -> dict:
    """Generate a structured study schedule using the local AI model."""

    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("Subject cannot be empty.")

    if len(subject) > 300:
        raise ValueError("Subject is too long.")

    if (
        not isinstance(duration_days, int)
        or isinstance(duration_days, bool)
        or not 1 <= duration_days <= 90
    ):
        raise ValueError("Duration must be between 1 and 90 days.")

    if (
        not isinstance(daily_study_hours, (int, float))
        or isinstance(daily_study_hours, bool)
        or not 0.5 <= daily_study_hours <= 12
    ):
        raise ValueError("Daily study hours must be between 0.5 and 12.")

    if skill_level not in VALID_SKILL_LEVELS:
        raise ValueError("Invalid skill level.")

    if not isinstance(learning_goal, str):
        raise ValueError("Learning goal must be text.")

    if len(learning_goal) > 1000:
        raise ValueError("Learning goal is too long.")

    prompt = f"""
Create a realistic educational study schedule.

Subject: {subject}
Duration: {duration_days} days
Daily study time: {daily_study_hours} hours
Skill level: {skill_level}
Learning goal: {learning_goal or "Build a strong understanding of the subject"}

Return ONLY valid JSON in this structure:

{{
    "title": "Study Plan Title",
    "subject": "{subject}",
    "duration_days": {duration_days},
    "daily_study_hours": {daily_study_hours},
    "skill_level": "{skill_level}",
    "days": [
        {{
            "day": 1,
            "topic": "Topic name",
            "learning_objectives": [
                "Objective 1",
                "Objective 2"
            ],
            "activities": [
                "Learning activity",
                "Practice activity"
            ],
            "revision_task": "Short revision task",
            "checkpoint": "How to evaluate learning"
        }}
    ],
    "final_recommendations": [
        "Recommendation 1",
        "Recommendation 2"
    ]
}}

Rules:
- Generate exactly {duration_days} days.
- Day numbers must start at 1 and be sequential.
- Keep the schedule realistic for the available daily study time.
- Arrange topics in a logical learning sequence.
- Include practical exercises and revision.
- Avoid unrealistic workloads.
- Do not invent certification facts or guarantees.
- Return JSON only, without markdown code fences.
"""

    response = generate_ai_response(
        prompt=prompt,
        temperature=0.3,
        max_tokens=2000
    )

    return _validate_study_schedule(
        response,
        subject,
        duration_days,
        daily_study_hours,
        skill_level
    )


def _validate_study_schedule(
    response: str,
    subject: str,
    duration_days: int,
    daily_study_hours: float,
    skill_level: str
) -> dict:
    """Parse and validate the AI-generated study schedule."""

    import json

    if not isinstance(response, str) or not response.strip():
        raise ValueError("AI returned an empty study schedule.")

    try:
        schedule = json.loads(response)
    except json.JSONDecodeError as exc:
        raise ValueError("AI returned invalid study plan JSON.") from exc

    if not isinstance(schedule, dict):
        raise ValueError("Study schedule must be a JSON object.")

    days = schedule.get("days")

    if not isinstance(days, list) or len(days) != duration_days:
        raise ValueError("Incorrect number of study days.")

    for index, day in enumerate(days, start=1):

        if not isinstance(day, dict):
            raise ValueError(f"Day {index} has an invalid structure.")

        if day.get("day") != index:
            raise ValueError("Study day numbers must be sequential.")

        for field in (
            "topic",
            "revision_task",
            "checkpoint"
        ):
            value = day.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Day {index} has invalid {field}."
                )

        for field in (
            "learning_objectives",
            "activities"
        ):
            value = day.get(field)

            if (
                not isinstance(value, list)
                or not value
                or not all(
                    isinstance(item, str) and item.strip()
                    for item in value
                )
            ):
                raise ValueError(
                    f"Day {index} has invalid {field}."
                )

    recommendations = schedule.get("final_recommendations")

    if (
        not isinstance(recommendations, list)
        or not all(
            isinstance(item, str) and item.strip()
            for item in recommendations
        )
    ):
        raise ValueError("Invalid final recommendations.")

    schedule["subject"] = subject
    schedule["duration_days"] = duration_days
    schedule["daily_study_hours"] = daily_study_hours
    schedule["skill_level"] = skill_level

    if not isinstance(schedule.get("title"), str):
        schedule["title"] = f"{subject} Study Plan"

    return schedule
