
import json

from sqlalchemy.orm import Session

from app.database.models import (
    User,
    KnowledgeDocument,
    KnowledgeChunk,
)
from app.services.text_chunking_service import split_text_into_chunks
from app.services.embedding_service import generate_embeddings


MAX_DOCUMENT_LENGTH = 100000
MAX_DOCUMENT_CHUNKS = 150
EMBEDDING_BATCH_SIZE = 100

ALLOWED_SOURCE_TYPES = {
    "certification",
    "pdf",
    "webpage",
    "manual"
}

ALLOWED_VERIFICATION_STATUSES = {
    "not_independently_verified",
    "independently_verified"
}


def store_knowledge_document(
    database: Session,
    title: str,
    content: str,
    source_type: str,
    user_id: int | None = None,
    source_url: str | None = None,
    verification_status: str = "not_independently_verified"
):
    """Store a document, its chunks, and their embeddings."""

    if not isinstance(title, str) or not title.strip():
        return False, "Document title is required."

    if len(title.strip()) > 255:
        return False, "Title cannot exceed 255 characters."

    if not isinstance(content, str) or not content.strip():
        return False, "Document content is required."

    if len(content) > MAX_DOCUMENT_LENGTH:
        return False, "Document exceeds the maximum size."

    if source_type not in ALLOWED_SOURCE_TYPES:
        return False, "Unsupported document source type."

    if verification_status not in ALLOWED_VERIFICATION_STATUSES:
        return False, "Invalid verification status."

    if verification_status == "independently_verified":
        return False, "Only authorized verification processes can verify documents."

    if user_id is not None:
        if (
            not isinstance(user_id, int)
            or isinstance(user_id, bool)
            or user_id <= 0
        ):
            return False, "Invalid user ID."

        if database.get(User, user_id) is None:
            return False, "User does not exist."    

    if source_url is not None:
        if not isinstance(source_url, str) or len(source_url) > 2048:
            return False, "Invalid source URL."

        source_url = source_url.strip() or None

    chunks = split_text_into_chunks(content)

    if not chunks:
        return False, "No usable text chunks were generated."

    if len(chunks) > MAX_DOCUMENT_CHUNKS:
        return False, "Document creates too many text chunks."

    try:
        # Generate every embedding before writing to the database.
        vectors = []

        for start in range(0, len(chunks), EMBEDDING_BATCH_SIZE):
            batch = chunks[start:start + EMBEDDING_BATCH_SIZE]
            vectors.extend(generate_embeddings(batch))

        if len(vectors) != len(chunks):
            return False, "Embedding count does not match chunk count."

        dimensions = {len(vector) for vector in vectors}

        if len(dimensions) != 1:
            return False, "Embedding dimensions are inconsistent."

        document = KnowledgeDocument(
            user_id=user_id,
            title=title.strip(),
            source_type=source_type,
            source_url=source_url,
            verification_status=verification_status
        )

        database.add(document)
        database.flush()

        for index, (chunk, vector) in enumerate(zip(chunks, vectors)):
            knowledge_chunk = KnowledgeChunk(
                document_id=document.id,
                chunk_index=index,
                content=chunk,
                embedding=json.dumps(vector),
                embedding_model="all-minilm"
            )

            database.add(knowledge_chunk)

        database.commit()
        database.refresh(document)

        return True, {
            "document_id": document.id,
            "title": document.title,
            "chunks_created": len(chunks),
            "embedding_dimensions": len(vectors[0])
        }

    except Exception:
        database.rollback()
        return False, "Unable to store knowledge document."


def get_knowledge_document(
    database: Session,
    document_id: int,
    user_id: int
):
    """Retrieve a document belonging to the specified student."""

    if (
        not isinstance(document_id, int)
        or isinstance(document_id, bool)
        or document_id <= 0
    ):
        return None

    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
    ):
        return None

    return (
        database.query(KnowledgeDocument)
        .filter(
            KnowledgeDocument.id == document_id,
            KnowledgeDocument.user_id == user_id
        )
        .first()
    )


def delete_knowledge_document(
    database: Session,
    document_id: int,
    user_id: int
):
    """Delete only a document owned by the specified student."""

    document = get_knowledge_document(
        database,
        document_id,
        user_id
    )

    if document is None:
        return False, "Document not found."

    try:
        database.delete(document)
        database.commit()

        return True, "Knowledge document deleted successfully."

    except Exception:
        database.rollback()
        return False, "Unable to delete knowledge document."
