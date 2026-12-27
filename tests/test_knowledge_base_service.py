
import json

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.db import Base
from app.database.models import (
    User,
    KnowledgeDocument,
    KnowledgeChunk,
)
from app.services.knowledge_base_service import (
    store_knowledge_document,
    get_knowledge_document,
    delete_knowledge_document,
)


@pytest.fixture
def database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(bind=engine)
    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def sample_user(database):
    user = User(
        full_name="Test Student",
        email="test@example.com",
        password_hash="test_hash",
    )

    database.add(user)
    database.commit()

    return user


@pytest.fixture
def mock_embeddings(monkeypatch):
    def fake_embeddings(texts):
        return [
            [0.1, 0.2, 0.3]
            for _ in texts
        ]

    monkeypatch.setattr(
        "app.services.knowledge_base_service.generate_embeddings",
        fake_embeddings,
    )


def test_store_knowledge_document(
    database, sample_user, mock_embeddings
):
    success, result = store_knowledge_document(
        database=database,
        title="Python Certification",
        content="Python programming and machine learning. " * 30,
        source_type="certification",
        user_id=sample_user.id,
    )

    assert success is True
    assert result["document_id"] > 0
    assert result["chunks_created"] > 0
    assert result["embedding_dimensions"] == 3


def test_store_document_creates_chunks(
    database, sample_user, mock_embeddings
):
    store_knowledge_document(
        database,
        "Machine Learning",
        "Machine learning concepts. " * 50,
        "manual",
        sample_user.id,
    )

    document = (
        database.query(KnowledgeDocument)
        .first()
    )

    chunks = (
        database.query(KnowledgeChunk)
        .filter(KnowledgeChunk.document_id == document.id)
        .all()
    )

    assert len(chunks) > 0
    assert all(chunk.content for chunk in chunks)

    for chunk in chunks:
        vector = json.loads(chunk.embedding)
        assert len(vector) == 3
        assert chunk.embedding_model == "all-minilm"


def test_student_document_is_private(
    database, sample_user, mock_embeddings
):
    second_user = User(
        full_name="Another Student",
        email="another@example.com",
        password_hash="test_hash",
    )

    database.add(second_user)
    database.commit()

    success, result = store_knowledge_document(
        database,
        "Private Notes",
        "My personal study notes.",
        "pdf",
        sample_user.id,
    )

    assert success is True

    document_id = result["document_id"]

    assert get_knowledge_document(
        database, document_id, sample_user.id
    ) is not None

    assert get_knowledge_document(
        database, document_id, second_user.id
    ) is None


def test_reject_invalid_document(database):
    success, message = store_knowledge_document(
        database,
        "",
        "Some content",
        "pdf",
    )

    assert success is False
    assert "title" in message.lower()


def test_reject_unsupported_source_type(
    database, sample_user
):
    success, message = store_knowledge_document(
        database,
        "Test Document",
        "Some content",
        "unknown",
        sample_user.id,
    )

    assert success is False
    assert "source type" in message.lower()


def test_reject_nonexistent_user(database, mock_embeddings):
    success, message = store_knowledge_document(
        database,
        "Test Document",
        "Some content",
        "pdf",
        999,
    )

    assert success is False
    assert "user" in message.lower()


def test_delete_knowledge_document(
    database, sample_user, mock_embeddings
):
    success, result = store_knowledge_document(
        database,
        "Temporary Notes",
        "Temporary learning material.",
        "pdf",
        sample_user.id,
    )

    assert success is True

    document_id = result["document_id"]

    deleted, message = delete_knowledge_document(
        database,
        document_id,
        sample_user.id,
    )

    assert deleted is True

    assert database.query(KnowledgeDocument).count() == 0
    assert database.query(KnowledgeChunk).count() == 0


def test_prevent_cross_student_deletion(
    database, sample_user, mock_embeddings
):
    second_user = User(
        full_name="Another Student",
        email="another@example.com",
        password_hash="test_hash",
    )

    database.add(second_user)
    database.commit()

    success, result = store_knowledge_document(
        database,
        "Private Notes",
        "Private student material.",
        "pdf",
        sample_user.id,
    )

    assert success is True

    deleted, message = delete_knowledge_document(
        database,
        result["document_id"],
        second_user.id,
    )

    assert deleted is False

    assert database.query(KnowledgeDocument).count() == 1


def test_reject_empty_content(database, sample_user):
    success, message = store_knowledge_document(
        database,
        "Empty Document",
        "   ",
        "pdf",
        sample_user.id,
    )

    assert success is False
    assert "content" in message.lower()

def test_student_cannot_create_independently_verified_document(
    database, sample_user, mock_embeddings
):
    success, message = store_knowledge_document(
        database=database,
        title="Unverified Notes",
        content="Student-provided certification information.",
        source_type="manual",
        user_id=sample_user.id,
        verification_status="independently_verified",
    )

    assert success is False
    assert "authorized" in message.lower()

    assert database.query(KnowledgeDocument).count() == 0
    
def test_student_cannot_delete_shared_document(
    database, sample_user, mock_embeddings
):
    success, result = store_knowledge_document(
        database=database,
        title="Shared Reference",
        content="Shared certification reference material.",
        source_type="manual",
        user_id=None,
    )

    assert success is True

    deleted, message = delete_knowledge_document(
        database,
        result["document_id"],
        sample_user.id,
    )

    assert deleted is False
    assert database.query(KnowledgeDocument).count() == 1