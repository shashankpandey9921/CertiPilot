
import json

from app.services.ai_assistant_service import generate_ai_response


VALID_LEVELS = {"Beginner", "Intermediate", "Advanced"}


def generate_revision_material(
    topic: str,
    skill_level: str = "Beginner",
    include_examples: bool = True,
    include_practice_questions: bool = True
) -> dict:
    """Generate structured revision material for a learning topic."""

    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if len(topic) > 300:
        raise ValueError("Topic is too long.")

    if skill_level not in VALID_LEVELS:
        raise ValueError("Invalid skill level.")

    if not isinstance(include_examples, bool):
        raise ValueError("include_examples must be a boolean.")

    if not isinstance(include_practice_questions, bool):
        raise ValueError(
            "include_practice_questions must be a boolean."
        )

    prompt = f"""
Act as an educational revision assistant.

Create revision material for the following topic.

Topic: {topic}
Skill level: {skill_level}
Include examples: {include_examples}
Include practice questions: {include_practice_questions}

Return ONLY valid JSON in this structure:

{{
    "title": "Revision title",
    "topic": "{topic}",
    "skill_level": "{skill_level}",
    "key_concepts": [
        {{
            "concept": "Concept name",
            "explanation": "Clear explanation"
        }}
    ],
    "important_points": [
        "Important point 1"
    ],
    "common_mistakes": [
        "Common mistake 1"
    ],
    "examples": [
        {{
            "title": "Example title",
            "problem": "Example problem",
            "solution": "Step-by-step solution"
        }}
    ],
    "practice_questions": [
        {{
            "question": "Practice question",
            "answer": "Answer"
        }}
    ],
    "revision_checklist": [
        "Revision item 1"
    ]
}}

Rules:
- Explain concepts accurately and clearly.
- Match the requested skill level.
- Use practical educational examples.
- Do not invent facts or references.
- If examples are disabled, return an empty examples list.
- If practice questions are disabled, return an empty practice_questions list.
- Include at least one key concept and one important point.
- Do not include markdown code fences.
- Return JSON only.
"""

    response = generate_ai_response(
        prompt=prompt,
        temperature=0.3,
        max_tokens=1800
    )

    return _validate_revision_material(
        response,
        topic,
        skill_level,
        include_examples,
        include_practice_questions
    )


def _validate_revision_material(
    response: str,
    topic: str,
    skill_level: str,
    include_examples: bool,
    include_practice_questions: bool
) -> dict:
    """Parse and validate AI-generated revision material."""

    if not isinstance(response, str) or not response.strip():
        raise ValueError("AI returned empty revision material.")

    try:
        material = json.loads(response)
    except json.JSONDecodeError as exc:
        raise ValueError("AI returned invalid revision JSON.") from exc

    if not isinstance(material, dict):
        raise ValueError("Revision material must be a JSON object.")

    if not isinstance(material.get("title"), str) or not material["title"].strip():
        raise ValueError("Revision title is missing.")

    list_fields = [
        "key_concepts",
        "important_points",
        "common_mistakes",
        "examples",
        "practice_questions",
        "revision_checklist"
    ]

    for field in list_fields:
        if not isinstance(material.get(field), list):
            raise ValueError(f"Invalid revision field: {field}.")

    if not material["key_concepts"]:
        raise ValueError("At least one key concept is required.")

    for index, concept in enumerate(material["key_concepts"], start=1):
        if (
            not isinstance(concept, dict)
            or not isinstance(concept.get("concept"), str)
            or not concept["concept"].strip()
            or not isinstance(concept.get("explanation"), str)
            or not concept["explanation"].strip()
        ):
            raise ValueError(f"Invalid key concept at position {index}.")

    for field in (
        "important_points",
        "common_mistakes",
        "revision_checklist"
    ):
        if not all(
            isinstance(item, str) and item.strip()
            for item in material[field]
        ):
            raise ValueError(f"Invalid items in {field}.")

    if not material["important_points"]:
        raise ValueError("Important points cannot be empty.")

    for index, example in enumerate(material["examples"], start=1):
        if (
            not isinstance(example, dict)
            or not all(
                isinstance(example.get(field), str)
                and example[field].strip()
                for field in ("title", "problem", "solution")
            )
        ):
            raise ValueError(f"Invalid example at position {index}.")

    for index, question in enumerate(
        material["practice_questions"], start=1
    ):
        if (
            not isinstance(question, dict)
            or not isinstance(question.get("question"), str)
            or not question["question"].strip()
            or not isinstance(question.get("answer"), str)
            or not question["answer"].strip()
        ):
            raise ValueError(
                f"Invalid practice question at position {index}."
            )

    if not include_examples and material["examples"]:
        raise ValueError("Examples must be empty when disabled.")

    if (
        not include_practice_questions
        and material["practice_questions"]
    ):
        raise ValueError(
            "Practice questions must be empty when disabled."
        )

    material["topic"] = topic
    material["skill_level"] = skill_level

    return material

