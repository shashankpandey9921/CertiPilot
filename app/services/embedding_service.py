
import math

import requests


OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "all-minilm"
REQUEST_TIMEOUT = (5, 60)
MAX_TEXT_LENGTH = 10000


def generate_embedding(text: str) -> list[float]:
    """Generate a numerical embedding using local Ollama."""

    if not isinstance(text, str):
        raise ValueError("Text must be a string.")

    text = text.strip()

    if not text:
        raise ValueError("Text cannot be empty.")

    if len(text) > MAX_TEXT_LENGTH:
        raise ValueError(
            f"Text cannot exceed {MAX_TEXT_LENGTH} characters."
        )

    payload = {
        "model": EMBEDDING_MODEL,
        "input": text
    }

    try:
        response = requests.post(
            OLLAMA_EMBED_URL,
            json=payload,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        result = response.json()

        embeddings = result.get("embeddings")

        if not isinstance(embeddings, list) or not embeddings:
            raise RuntimeError("Ollama returned no embeddings.")

        vector = embeddings[0]

        if not isinstance(vector, list) or not vector:
            raise RuntimeError("Invalid embedding vector.")

        if not all(
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            for value in vector
        ):
            raise RuntimeError("Embedding contains invalid numerical values.")

        return [float(value) for value in vector]

    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama. Make sure Ollama is running."
        ) from exc

    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            "Ollama embedding request timed out."
        ) from exc

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            f"Ollama embedding API error: {exc}"
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Embedding request failed: {exc}"
        ) from exc


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for multiple text chunks."""

    if not isinstance(texts, list):
        raise ValueError("Texts must be provided as a list.")

    if not texts:
        return []

    if len(texts) > 100:
        raise ValueError("Maximum 100 texts per batch.")

    if not all(isinstance(text, str) for text in texts):
        raise ValueError("Every item must be a string.")

    if any(not text.strip() for text in texts):
        raise ValueError("Text entries cannot be empty.")

    if any(len(text) > MAX_TEXT_LENGTH for text in texts):
        raise ValueError("A text entry exceeds the maximum length.")

    payload = {
        "model": EMBEDDING_MODEL,
        "input": texts
    }

    try:
        response = requests.post(
            OLLAMA_EMBED_URL,
            json=payload,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        result = response.json()
        embeddings = result.get("embeddings")

        if not isinstance(embeddings, list):
            raise RuntimeError("Invalid embedding response.")

        if len(embeddings) != len(texts):
            raise RuntimeError("Embedding count does not match input count.")

        vectors = []

        for vector in embeddings:
            if not isinstance(vector, list) or not vector:
                raise RuntimeError("Invalid embedding vector.")

            if not all(
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
                for value in vector
            ):
                raise RuntimeError("Embedding contains invalid values.")

            vectors.append([float(value) for value in vector])

        dimensions = {len(vector) for vector in vectors}

        if len(dimensions) != 1:
            raise RuntimeError("Embedding dimensions do not match.")

        return vectors

    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError("Cannot connect to Ollama.") from exc

    except requests.exceptions.Timeout as exc:
        raise RuntimeError("Embedding request timed out.") from exc

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(f"Ollama API error: {exc}") from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Embedding request failed: {exc}") from exc
