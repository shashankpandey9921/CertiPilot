
import re


DEFAULT_CHUNK_SIZE = 800
DEFAULT_CHUNK_OVERLAP = 120


def clean_text(text: str) -> str:
    """Normalize whitespace while preserving paragraph boundaries."""
    if not isinstance(text, str):
        raise ValueError("Text must be a string.")

    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_text_into_chunks(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """Split text into overlapping chunks using character positions."""

    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise ValueError("Chunk size must be an integer.")

    if not isinstance(chunk_overlap, int) or isinstance(chunk_overlap, bool):
        raise ValueError("Chunk overlap must be an integer.")

    if chunk_size < 100 or chunk_size > 5000:
        raise ValueError("Chunk size must be between 100 and 5000.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    cleaned_text = clean_text(text)

    if not cleaned_text:
        return []

    chunks = []
    start = 0
    text_length = len(cleaned_text)

    while start < text_length:
        end = min(start + chunk_size, text_length)

        # Prefer ending at a nearby word boundary.
        if end < text_length:
            boundary = cleaned_text.rfind(" ", start, end)

            if boundary > start + chunk_size // 2:
                end = boundary

        chunk = cleaned_text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = max(start + 1, end - chunk_overlap)
        start = next_start

    return chunks
