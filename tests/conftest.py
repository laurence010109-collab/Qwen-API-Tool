"""Shared test fixtures for Qwen Multimodal Chat."""

import base64
from collections.abc import Callable
from typing import Any

import pytest

from src.models.conversation import Conversation, Message
from src.models.media import MediaAttachment, MediaType


@pytest.fixture
def mock_openai_client(mocker: Any) -> Any:
    """Provide a mocked OpenAI client for testing."""
    return mocker.MagicMock()


@pytest.fixture
def sample_media_attachment() -> Callable[..., MediaAttachment]:
    """Factory fixture that creates a MediaAttachment with dummy image bytes."""

    def _create(
        media_type: MediaType = MediaType.IMAGE,
        file_name: str = "test.png",
        file_format: str = "png",
    ) -> MediaAttachment:
        dummy_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        base64_data = base64.b64encode(dummy_bytes).decode("ascii")
        return MediaAttachment(
            media_type=media_type,
            file_name=file_name,
            file_format=file_format,
            file_size_bytes=len(dummy_bytes),
            raw_bytes=dummy_bytes,
            base64_data=base64_data,
        )

    return _create


@pytest.fixture
def sample_conversation() -> Callable[..., Conversation]:
    """Factory fixture that creates a Conversation with optional messages."""

    def _create(
        messages: list[Message] | None = None,
        is_processing: bool = False,
    ) -> Conversation:
        return Conversation(
            messages=messages or [],
            is_processing=is_processing,
        )

    return _create
