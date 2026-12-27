
import pytest
from unittest.mock import patch

from app.services.conversation_service import (
    create_conversation,
    get_conversation_history,
    send_message,
    delete_conversation,
)


def test_create_conversation():
    conversation_id = create_conversation(1)

    assert isinstance(conversation_id, str)
    assert len(conversation_id) > 0


def test_invalid_user_id():
    with pytest.raises(ValueError):
        create_conversation(0)

    with pytest.raises(ValueError):
        create_conversation(-1)

    with pytest.raises(ValueError):
        create_conversation(True)


def test_empty_conversation_history():
    conversation_id = create_conversation(1)

    history = get_conversation_history(1, conversation_id)

    assert history == []


def test_user_cannot_access_another_users_conversation():
    conversation_id = create_conversation(1)

    with pytest.raises(ValueError):
        get_conversation_history(2, conversation_id)


def test_invalid_conversation():
    with pytest.raises(ValueError):
        get_conversation_history(1, "invalid-id")


@patch("app.services.conversation_service.generate_ai_response")
def test_send_message(mock_ai):
    mock_ai.return_value = "Python is a programming language."

    conversation_id = create_conversation(1)

    result = send_message(
        1,
        conversation_id,
        "What is Python?"
    )

    assert result == "Python is a programming language."

    history = get_conversation_history(1, conversation_id)

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_empty_message_rejected():
    conversation_id = create_conversation(1)

    with pytest.raises(ValueError):
        send_message(1, conversation_id, "")


def test_long_message_rejected():
    conversation_id = create_conversation(1)

    with pytest.raises(ValueError):
        send_message(1, conversation_id, "A" * 10001)


def test_invalid_context_rejected():
    conversation_id = create_conversation(1)

    with pytest.raises(ValueError):
        send_message(1, conversation_id, "Hello", context=123)


def test_long_context_rejected():
    conversation_id = create_conversation(1)

    with pytest.raises(ValueError):
        send_message(
            1,
            conversation_id,
            "Hello",
            context="A" * 12001
        )


@patch("app.services.conversation_service.generate_ai_response")
def test_conversation_history_limit(mock_ai):
    mock_ai.return_value = "Response"

    conversation_id = create_conversation(1)

    for i in range(8):
        send_message(1, conversation_id, f"Question {i}")

    history = get_conversation_history(1, conversation_id)

    assert len(history) == 12


def test_delete_conversation():
    conversation_id = create_conversation(1)

    result = delete_conversation(1, conversation_id)

    assert result is True

    with pytest.raises(ValueError):
        get_conversation_history(1, conversation_id)


def test_user_cannot_delete_another_users_conversation():
    conversation_id = create_conversation(1)

    with pytest.raises(ValueError):
        delete_conversation(2, conversation_id)

