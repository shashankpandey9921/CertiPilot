
import json
import re

from app.services.ai_assistant_service import generate_ai_response


VALID_DIFFICULTIES = {"Easy", "Medium", "Hard"}


def generate_assessment(
    topic: str,
    number_of_questions: int = 5,
    difficulty: str = "Medium"
) -> dict:
    """Generate a structured multiple-choice learning assessment."""

    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if len(topic) > 300:
        raise ValueError("Topic is too long.")

    if (
        not isinstance(number_of_questions, int)
        or isinstance(number_of_questions, bool)
        or not 1 <= number_of_questions <= 20
    ):
        raise ValueError("Question count must be between 1 and 20.")

    if difficulty not in VALID_DIFFICULTIES:
        raise ValueError("Invalid difficulty level.")

    prompt = f"""
Create a multiple-choice educational assessment.

Topic: {topic}
Number of questions: {number_of_questions}
Difficulty: {difficulty}

Return ONLY valid JSON in this exact structure:

{{
  "title": "Assessment title",
  "topic": "{topic}",
  "difficulty": "{difficulty}",
  "questions": [
    {{
      "question": "Question text",
      "options": {{
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
      }},
      "correct_answer": "A",
      "explanation": "Short explanation"
    }}
  ]
}}

Rules:
- Generate exactly {number_of_questions} questions.
- Each question must have four distinct options.
- Only one option should be correct.
- correct_answer must be A, B, C, or D.
- Explanations must be educational and accurate.
- Do not include markdown code fences.
- Do not add text outside the JSON.
"""

    response = generate_ai_response(
        prompt=prompt,
        temperature=0.3,
        max_tokens=2000
    )

    return _validate_assessment(
        response,
        topic,
        number_of_questions,
        difficulty
    )


def _validate_assessment(
    response: str,
    topic: str,
    expected_questions: int,
    difficulty: str
) -> dict:
    """Parse and validate the generated assessment."""

    if not isinstance(response, str) or not response.strip():
        raise ValueError("AI returned an empty assessment.")

    # Extract JSON if the model includes code fences or extra text.
    match = re.search(r"\{.*\}", response, re.DOTALL)

    if not match:
        raise ValueError("AI did not return valid JSON.")

    try:
        assessment = json.loads(match.group())
    except json.JSONDecodeError as exc:
        raise ValueError("AI returned invalid assessment JSON.") from exc

    if not isinstance(assessment, dict):
        raise ValueError("Assessment must be a JSON object.")

    questions = assessment.get("questions")

    if not isinstance(questions, list):
        raise ValueError("Assessment questions must be a list.")

    if len(questions) != expected_questions:
        raise ValueError("Incorrect number of generated questions.")

    for index, question in enumerate(questions, start=1):

        if not isinstance(question, dict):
            raise ValueError(f"Question {index} is invalid.")

        question_text = question.get("question")
        options = question.get("options")
        correct_answer = question.get("correct_answer")
        explanation = question.get("explanation")

        if not isinstance(question_text, str) or not question_text.strip():
            raise ValueError(f"Question {index} has no question text.")

        if not isinstance(options, dict):
            raise ValueError(f"Question {index} has invalid options.")

        if set(options.keys()) != {"A", "B", "C", "D"}:
            raise ValueError(f"Question {index} must have four options.")

        if not all(
            isinstance(value, str) and value.strip()
            for value in options.values()
        ):
            raise ValueError(f"Question {index} has empty options.")

        if len(set(options.values())) != 4:
            raise ValueError(f"Question {index} has duplicate options.")

        if correct_answer not in {"A", "B", "C", "D"}:
            raise ValueError(f"Question {index} has an invalid answer.")

        if not isinstance(explanation, str) or not explanation.strip():
            raise ValueError(f"Question {index} has no explanation.")

    assessment["topic"] = topic
    assessment["difficulty"] = difficulty

    if not isinstance(assessment.get("title"), str):
        assessment["title"] = f"{topic} Assessment"

    return assessment


def evaluate_assessment(
    assessment: dict,
    student_answers: dict
) -> dict:
    """Evaluate student answers and calculate the assessment score."""

    if not isinstance(assessment, dict):
        raise ValueError("Invalid assessment.")

    questions = assessment.get("questions")

    if not isinstance(questions, list) or not questions:
        raise ValueError("Assessment contains no questions.")

    if not isinstance(student_answers, dict):
        raise ValueError("Student answers must be a dictionary.")

    correct = 0
    results = []

    for index, question in enumerate(questions, start=1):

        if not isinstance(question, dict):
            raise ValueError("Assessment contains an invalid question.")

        correct_answer = question.get("correct_answer")

        if correct_answer not in {"A", "B", "C", "D"}:
            raise ValueError("Assessment contains an invalid answer key.")

        student_answer = student_answers.get(str(index))

        is_correct = student_answer == correct_answer

        if is_correct:
            correct += 1

        results.append({
            "question_number": index,
            "student_answer": student_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "explanation": question.get("explanation", "")
        })

    total = len(questions)

    return {
        "total_questions": total,
        "correct_answers": correct,
        "incorrect_answers": total - correct,
        "score_percentage": round((correct / total) * 100, 2),
        "results": results
    }
