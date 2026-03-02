from __future__ import annotations

from unittest.mock import MagicMock

import openai
import pytest

from src.api.qwen_client import send_multimodal_message
from src.components.media_upload import process_uploaded_file
from src.models.conversation import Conversation
from src.models.media import MediaType


def test_image_chat_full_flow(monkeypatch):
    mock_file = MagicMock()
    mock_file.name = "test.png"
    mock_file.read.return_value = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100

    attachment = process_uploaded_file(mock_file)
    assert attachment.media_type == MediaType.IMAGE

    conversation = Conversation()
    conversation.add_user_message(text="Describe this image", media=[attachment])

    chunk = MagicMock()
    chunk.choices = [MagicMock()]
    chunk.choices[0].delta.content = "This is a test image."
    mock_response = MagicMock()
    mock_response.__iter__ = MagicMock(return_value=iter([chunk]))
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response
    monkeypatch.setattr("src.api.qwen_client._create_client", lambda: mock_client)

    result = list(
        send_multimodal_message(conversation, [attachment], "Describe this image")
    )
    assert result == ["This is a test image."]

    conversation.add_assistant_message("This is a test image.")

    assert len(conversation.messages) == 2
    assert len(conversation.messages[0].media) == 1
    assert conversation.messages[0].media[0].media_type == MediaType.IMAGE
    assert conversation.messages[1].text == "This is a test image."


def test_api_timeout_error_handling(monkeypatch, sample_media_attachment):
    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = openai.APITimeoutError(request=MagicMock())
    monkeypatch.setattr("src.api.qwen_client._create_client", lambda: mock_client)

    attachment = sample_media_attachment()
    conversation = Conversation()
    conversation.add_user_message(text="Describe", media=[attachment])

    with pytest.raises(openai.APITimeoutError):
        list(send_multimodal_message(conversation, [attachment], "Describe"))


def test_api_rate_limit_error_handling(monkeypatch, sample_media_attachment):
    mock_client = MagicMock()
    mock_client.chat.completions.create.side_effect = openai.RateLimitError(
        "rate limit", response=MagicMock(), body=None
    )
    monkeypatch.setattr("src.api.qwen_client._create_client", lambda: mock_client)

    attachment = sample_media_attachment()
    conversation = Conversation()
    conversation.add_user_message(text="Describe", media=[attachment])

    with pytest.raises(openai.RateLimitError):
        list(send_multimodal_message(conversation, [attachment], "Describe"))
