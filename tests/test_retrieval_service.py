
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
from app.services.retrieval_service import retrieve_relevant_chunks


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
def sample_users(database):
    user1 = User(
        full_name="Student One",
        email="one@example.com",
        password_hash="test_hash",
    )

    user2 = User(
        full_name="Student Two",
        email="two@example.com",
        password_hash="test_hash",
    )

    database.add_all([user1, user2])
    database.commit()

    return user1, user2


@pytest.fixture
def mock_retrieval(monkeypatch):
    monkeypatch.setattr(
        "app.services.retrieval_service.generate_embedding",
        lambda query: [1.0, 0.0, 0.0],
    )


def add_document(
    database,
    title,
    user_id,
    content,
    embedding,
):
    document = KnowledgeDocument(
        user_id=user_id,
        title=title,
        source_type="manual",
        verification_status="not_independently_verified",
    )

    database.add(document)
    database.flush()

    chunk = KnowledgeChunk(
        document_id=document.id,
        chunk_index=0,
        content=content,
        embedding=json.dumps(embedding),
        embedding_model="all-minilm",
    )

    database.add(chunk)
    database.commit()

    return document


def test_retrieve_relevant_chunk(
    database, sample_users, mock_retrieval
):
    user1, _ = sample_users

    add_document(
        database,
        "Python Learning",
        user1.id,
        "Python programming fundamentals.",
        [1.0, 0.0, 0.0],
    )

    success, results = retrieve_relevant_chunks(
        database,
        user1.id,
        "Explain Python",
    )

    assert success is True
    assert len(results) == 1
    assert results[0]["document_title"] == "Python Learning"
    assert results[0]["similarity_score"] == 1.0


def test_student_cannot_retrieve_other_students_documents(
    database, sample_users, mock_retrieval
):
    user1, user2 = sample_users

    add_document(
        database,
        "Private Notes",
        user1.id,
        "Private student information.",
        [1.0, 0.0, 0.0],
    )

    success, results = retrieve_relevant_chunks(
        database,
        user2.id,
        "Find private notes",
    )

    assert success is True
    assert results == []


def test_retrieve_shared_documents(
    database, sample_users, mock_retrieval
):
    user1, _ = sample_users

    add_document(
        database,
        "Shared Python Guide",
        None,
        "Python learning guide.",
        [1.0, 0.0, 0.0],
    )

    success, results = retrieve_relevant_chunks(
        database,
        user1.id,
        "Python guide",
    )

    assert success is True
    assert len(results) == 1
    assert results[0]["document_title"] == "Shared Python Guide"


def test_retrieve_shared_and_private_documents(
    database, sample_users, mock_retrieval
):
    user1, _ = sample_users

    add_document(
        database,
        "Shared Guide",
        None,
        "Shared learning material.",
        [1.0, 0.0, 0.0],
    )

    add_document(
        database,
        "Private Guide",
        user1.id,
        "Personal learning material.",
        [1.0, 0.0, 0.0],
    )

    success, results = retrieve_relevant_chunks(
        database,
        user1.id,
        "Learning guide",
    )

    assert success is True
    assert len(results) == 2


def test_top_k_limits_results(
    database, sample_users, mock_retrieval
):
    user1, _ = sample_users

    for index in range(3):
        add_document(
            database,
            f"Guide {index}",
            user1.id,
            f"Learning material {index}.",
            [1.0, 0.0, 0.0],
        )

    success, results = retrieve_relevant_chunks(
        database,
        user1.id,
        "Learning material",
        top_k=2,
    )

    assert success is True
    assert len(results) == 2


def test_similarity_threshold_filters_results(
    database, sample_users, mock_retrieval
):
    user1, _ = sample_users

    add_document(
        database,
        "Unrelated Guide",
        user1.id,
        "Unrelated material.",
        [0.0, 1.0, 0.0],
    )

    success, results = retrieve_relevant_chunks(
        database,
        user1.id,
        "Python programming",
        min_similarity=0.5,
    )

    assert success is True
    assert results == []


@pytest.mark.parametrize(
    "user_id, query, top_k, min_similarity",
    [
        (0, "Python", 5, 0.2),
        (-1, "Python", 5, 0.2),
        (1, "", 5, 0.2),
        (1, "Python", 0, 0.2),
        (1, "Python", 21, 0.2),
        (1, "Python", 5, 1.5),
        (1, "Python", 5, -0.1),
    ],
)
def test_reject_invalid_inputs(
    database,
    mock_retrieval,
    user_id,
    query,
    top_k,
    min_similarity,
):
    success, message = retrieve_relevant_chunks(
        database,
        user_id,
        query,
        top_k,
        min_similarity,
    )

    assert success is False
    assert isinstance(message, str)

def test_reject_nonexistent_user(
    database, mock_retrieval
):
    success, message = retrieve_relevant_chunks(
        database,
        999,
        "Python learning",
    )

    assert success is False
    assert "user" in message.lower()


@pytest.mark.parametrize("user_id", [True, False])
def test_reject_boolean_user_id(
    database, mock_retrieval, user_id
):
    success, message = retrieve_relevant_chunks(
        database,
        user_id,
        "Python learning",
    )

    assert success is False
    assert "user" in message.lower()
    