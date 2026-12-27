
import math


def cosine_similarity(
    vector_one: list[float],
    vector_two: list[float]
) -> float:
    """Calculate cosine similarity between two numerical vectors."""

    if not isinstance(vector_one, list) or not isinstance(vector_two, list):
        raise ValueError("Both vectors must be lists.")

    if not vector_one or not vector_two:
        raise ValueError("Vectors cannot be empty.")

    if len(vector_one) != len(vector_two):
        raise ValueError("Vectors must have matching dimensions.")

    for vector in (vector_one, vector_two):
        if not all(
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            for value in vector
        ):
            raise ValueError("Vectors must contain finite numbers.")

    dot_product = sum(
        a * b for a, b in zip(vector_one, vector_two)
    )

    magnitude_one = math.sqrt(sum(a * a for a in vector_one))
    magnitude_two = math.sqrt(sum(b * b for b in vector_two))

    if magnitude_one == 0 or magnitude_two == 0:
        raise ValueError("Zero vectors cannot be compared.")

    similarity = dot_product / (magnitude_one * magnitude_two)

    # Protect against minor floating-point rounding errors.
    return max(-1.0, min(1.0, similarity))
