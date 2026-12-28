
import json

from app.services.ai_assistant_service import generate_ai_response


VALID_SKILL_LEVELS = {"Beginner", "Intermediate", "Advanced"}


def generate_study_schedule(
    subject: str,
    duration_days: int = 7,
    daily_study_hours: float = 2,
    skill_level: str = "Beginner",
    learning_goal: str = ""
) -> dict:
    """Generate and validate a structured AI study schedule."""

    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("Subject cannot be empty.")

    subject = subject.strip()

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

    learning_goal = learning_goal.strip()

    if len(learning_goal) > 1000:
        raise ValueError("Learning goal is too long.")

    prompt = f"""
Create a realistic educational study schedule.

Subject: {subject}
Duration: EXACTLY {duration_days} days
Daily study time: {daily_study_hours} hours
Skill level: {skill_level}
Learning goal: {learning_goal or "Build a strong understanding"}

Return ONLY valid JSON with these fields:
- title
- subject
- duration_days
- daily_study_hours
- skill_level
- days
- final_recommendations

Each day must contain:
- day
- topic
- learning_objectives
- activities
- revision_task
- checkpoint

IMPORTANT:
- The days array MUST contain exactly {duration_days} objects.
- Day numbers must run from 1 to {duration_days}.
- Never generate day {duration_days + 1}.
- Return JSON only. No markdown or explanations.
"""

    last_error = None

    # Maximum two attempts to correct malformed or invalid output.
    for attempt in range(2):

        current_prompt = prompt

        if attempt == 1:
            current_prompt += f"""

CORRECTION REQUIRED:
Your previous response did not pass validation.

Generate a completely new JSON response.
It MUST contain exactly {duration_days} sequential days.
Do not add extra days.
"""

        response = generate_ai_response(
            prompt=current_prompt,
            temperature=0.2,
            max_tokens=4000
        )

        try:
            return _validate_study_schedule(
                response,
                subject,
                duration_days,
                daily_study_hours,
                skill_level
            )

        except ValueError as error:
            last_error = error

    raise ValueError(
        f"Could not generate a valid {duration_days}-day study plan. "
        f"Please try again. Details: {last_error}"
    )


def _validate_study_schedule(
    response: str,
    subject: str,
    duration_days: int,
    daily_study_hours: float,
    skill_level: str
) -> dict:
    """Parse and validate the generated study schedule."""

    if not isinstance(response, str) or not response.strip():
        raise ValueError("AI returned an empty study schedule.")

    try:
        schedule = json.loads(response.strip())

    except json.JSONDecodeError as exc:
        raise ValueError("AI returned invalid study plan JSON.") from exc

    if not isinstance(schedule, dict):
        raise ValueError("Study schedule must be a JSON object.")

    days = schedule.get("days")

    if not isinstance(days, list) or len(days) != duration_days:
        raise ValueError(
            f"Expected exactly {duration_days} study days."
        )

    for index, day in enumerate(days, start=1):

        if not isinstance(day, dict):
            raise ValueError(f"Day {index} has an invalid structure.")

        if day.get("day") != index:
            raise ValueError("Study day numbers must be sequential.")

        for field in ("topic", "revision_task", "checkpoint"):

            value = day.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Day {index} has invalid {field}.")

        for field in ("learning_objectives", "activities"):

            value = day.get(field)

            if (
                not isinstance(value, list)
                or not value
                or not all(
                    isinstance(item, str) and item.strip()
                    for item in value
                )
            ):
                raise ValueError(f"Day {index} has invalid {field}.")

    recommendations = schedule.get("final_recommendations")

    if (
        not isinstance(recommendations, list)
        or not recommendations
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

    if (
        not isinstance(schedule.get("title"), str)
        or not schedule["title"].strip()
    ):
        schedule["title"] = f"{subject} Study Plan"

    return schedule
