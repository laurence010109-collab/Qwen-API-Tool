from __future__ import annotations

from unittest.mock import MagicMock

from src.api.qwen_client import build_message_history, send_multimodal_message
from src.models.conversation import Conversation, Message, MessageRole


def test_build_message_history_empty(sample_conversation):
    conversation = sample_conversation()
    result = build_message_history(conversation)
    assert result == []


def test_build_message_history_with_messages(sample_conversation, sample_media_attachment):
    attachment = sample_media_attachment()
    conversation = sample_conversation(
        messages=[
            Message(role=MessageRole.USER, text="Describe this", media=[attachment]),
            Message(role=MessageRole.ASSISTANT, text="It shows a test image."),
        ]
    )
    result = build_message_history(conversation)
    assert len(result) == 2
    assert result[0]["role"] == "user"
    assert result[0]["content"] == "[Image] Describe this"
    assert result[1]["role"] == "assistant"
    assert result[1]["content"] == "It shows a test image."


def test_build_message_history_skips_errors(sample_conversation):
    conversation = sample_conversation(
        messages=[
            Message(role=MessageRole.USER, text="Hi"),
            Message(role=MessageRole.ASSISTANT, text="", error="Something went wrong"),
            Message(role=MessageRole.ASSISTANT, text="Hello!"),
        ]
    )
    result = build_message_history(conversation)
    assert len(result) == 2
    assert result[0]["content"] == "Hi"
    assert result[1]["content"] == "Hello!"


def test_send_multimodal_message_yields_chunks(monkeypatch, sample_media_attachment):
    chunk1 = MagicMock()
    chunk1.choices = [MagicMock()]
    chunk1.choices[0].delta.content = "Hello"

    chunk2 = MagicMock()
    chunk2.choices = [MagicMock()]
    chunk2.choices[0].delta.content = " world"

    mock_response = MagicMock()
    mock_response.__iter__ = MagicMock(return_value=iter([chunk1, chunk2]))

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    monkeypatch.setattr("src.api.qwen_client._create_client", lambda: mock_client)

    attachment = sample_media_attachment()
    conversation = Conversation()

    result = list(send_multimodal_message(conversation, [attachment], "describe"))
    assert result == ["Hello", " world"]
