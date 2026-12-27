
import json

from sqlalchemy.orm import Session

from app.database.models import User, KnowledgeDocument, KnowledgeChunk
from app.services.embedding_service import generate_embedding
from app.services.similarity_service import cosine_similarity


DEFAULT_TOP_K = 5
MAX_TOP_K = 20
MIN_SIMILARITY_SCORE = 0.20


def retrieve_relevant_chunks(
    database: Session,
    user_id: int,
    query: str,
    top_k: int = DEFAULT_TOP_K,
    min_similarity: float = MIN_SIMILARITY_SCORE,
):
    """Retrieve the most relevant shared and student-owned knowledge chunks."""

    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
    ):
        return False, "Invalid user ID."

    if not isinstance(query, str) or not query.strip():
        return False, "Search query is required."

    if len(query) > 10000:
        return False, "Search query is too long."

    if (
        not isinstance(top_k, int)
        or isinstance(top_k, bool)
        or not 1 <= top_k <= MAX_TOP_K
    ):
        return False, "top_k must be between 1 and 20."

    if (
        isinstance(min_similarity, bool)
        or not isinstance(min_similarity, (int, float))
        or not 0 <= min_similarity <= 1
    ):
        return False, "Minimum similarity must be between 0 and 1."
    if database.get(User, user_id) is None:
        return False, "User does not exist."
    try:
        # Generate embedding for the student's question.
        query_vector = generate_embedding(query.strip())

        # Retrieve only shared documents and documents owned by this user.
        results = (
            database.query(KnowledgeChunk, KnowledgeDocument)
            .join(
                KnowledgeDocument,
                KnowledgeChunk.document_id == KnowledgeDocument.id,
            )
            .filter(
                (
                    (KnowledgeDocument.user_id == user_id)
                    | (KnowledgeDocument.user_id.is_(None))
                ),
                KnowledgeChunk.embedding_model == "all-minilm",
            )
            .all()
        )

        scored_chunks = []

        for chunk, document in results:
            try:
                stored_vector = json.loads(chunk.embedding)

                if not isinstance(stored_vector, list):
                    continue

                score = cosine_similarity(
                    query_vector,
                    stored_vector,
                )

                if score >= min_similarity:
                    scored_chunks.append({
                        "chunk_id": chunk.id,
                        "document_id": document.id,
                        "document_title": document.title,
                        "source_type": document.source_type,
                        "source_url": document.source_url,
                        "verification_status": (
                            document.verification_status
                        ),
                        "chunk_index": chunk.chunk_index,
                        "content": chunk.content,
                        "similarity_score": round(score, 4),
                    })

            except (ValueError, TypeError, json.JSONDecodeError):
                # Ignore malformed stored vectors.
                continue

        scored_chunks.sort(
            key=lambda item: item["similarity_score"],
            reverse=True,
        )

        return True, scored_chunks[:top_k]

    except Exception:
        return False, "Unable to retrieve relevant knowledge chunks."
