
import pytest

from app.services.rag_service import answer_with_knowledge_base


@pytest.fixture
def mock_rag_dependencies(monkeypatch):
    retrieved_chunks = [
        {
            "document_id": 1,
            "document_title": "Python Certification Guide",
            "source_type": "pdf",
            "source_url": "https://example.com/python",
            "verification_status": "not_independently_verified",
            "chunk_index": 0,
            "content": "Python is a programming language.",
            "similarity_score": 0.95,
        }
    ]

    monkeypatch.setattr(
        "app.services.rag_service.retrieve_relevant_chunks",
        lambda **kwargs: (True, retrieved_chunks),
    )

    monkeypatch.setattr(
        "app.services.rag_service.generate_ai_response",
        lambda **kwargs: "Python is a popular programming language.",
    )


def test_rag_answer_generation(
    mock_rag_dependencies,
):
    success, result = answer_with_knowledge_base(
        database=None,
        user_id=1,
        question="What is Python?",
    )

    assert success is True
    assert "Python" in result["answer"]
    assert result["retrieval_used"] is True
    assert len(result["sources"]) == 1


def test_rag_returns_source_information(
    mock_rag_dependencies,
):
    success, result = answer_with_knowledge_base(
        None,
        1,
        "Explain Python",
    )

    assert success is True

    source = result["sources"][0]

    assert source["document_id"] == 1
    assert source["document_title"] == "Python Certification Guide"
    assert source["verification_status"] == "not_independently_verified"


def test_rag_handles_no_relevant_documents(monkeypatch):
    monkeypatch.setattr(
        "app.services.rag_service.retrieve_relevant_chunks",
        lambda **kwargs: (True, []),
    )

    success, result = answer_with_knowledge_base(
        None,
        1,
        "Explain an unknown topic",
    )

    assert success is True
    assert result["sources"] == []
    assert result["retrieval_used"] is False
    assert "couldn't find" in result["answer"].lower()


def test_rag_handles_retrieval_failure(monkeypatch):
    monkeypatch.setattr(
        "app.services.rag_service.retrieve_relevant_chunks",
        lambda **kwargs: (False, "Retrieval failed."),
    )

    success, message = answer_with_knowledge_base(
        None,
        1,
        "Explain Python",
    )

    assert success is False
    assert message == "Retrieval failed."


def test_rag_rejects_invalid_user_id():
    success, message = answer_with_knowledge_base(
        None,
        0,
        "Explain Python",
    )

    assert success is False
    assert "user" in message.lower()


def test_rag_rejects_empty_question():
    success, message = answer_with_knowledge_base(
        None,
        1,
        "   ",
    )

    assert success is False
    assert "question" in message.lower()


@pytest.mark.parametrize("top_k", [0, 6, -1, True])
def test_rag_rejects_invalid_top_k(top_k):
    success, message = answer_with_knowledge_base(
        None,
        1,
        "Explain Python",
        top_k=top_k,
    )

    assert success is False
    assert "top_k" in message.lower()


def test_rag_handles_ai_failure(monkeypatch):
    monkeypatch.setattr(
        "app.services.rag_service.retrieve_relevant_chunks",
        lambda **kwargs: (
            True,
            [{
                "document_id": 1,
                "document_title": "Python Guide",
                "source_type": "manual",
                "source_url": None,
                "verification_status": "not_independently_verified",
                "chunk_index": 0,
                "content": "Python basics.",
                "similarity_score": 0.9,
            }],
        ),
    )

    def failing_ai(**kwargs):
        raise RuntimeError("AI unavailable")

    monkeypatch.setattr(
        "app.services.rag_service.generate_ai_response",
        failing_ai,
    )

    success, message = answer_with_knowledge_base(
        None,
        1,
        "Explain Python",
    )

    assert success is False
    assert "unable to generate" in message.lower()

