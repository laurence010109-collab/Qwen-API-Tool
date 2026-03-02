from __future__ import annotations

from collections.abc import Generator
from typing import Any

from openai import OpenAI

from src.config import DASHSCOPE_API_KEY, QWEN_API_ENDPOINT, QWEN_MODEL
from src.models.conversation import Conversation
from src.models.media import MediaAttachment
from src.utils.media import build_api_content_block


def _create_client() -> OpenAI:
    """Create an OpenAI-compatible client configured for DashScope/Qwen."""
    return OpenAI(
        api_key=DASHSCOPE_API_KEY,
        base_url=QWEN_API_ENDPOINT,
    )


def build_message_history(conversation: Conversation) -> list[dict[str, Any]]:
    """Convert conversation messages to API format (role/content dicts)."""
    history: list[dict[str, Any]] = []
    for msg in conversation.messages:
        if msg.role.value == "user":
            if msg.media is not None:
                tag = f"[{msg.media.media_type.value.capitalize()}]"
                history.append({"role": "user", "content": f"{tag} {msg.text}"})
            else:
                history.append({"role": "user", "content": msg.text})
        else:
            if msg.error:
                continue
            history.append({"role": "assistant", "content": msg.text})
    return history


def send_multimodal_message(
    conversation: Conversation,
    attachment: MediaAttachment,
    prompt: str,
) -> Generator[str, None, None]:
    """Stream a multimodal request to Qwen and yield response text chunks."""
    client = _create_client()

    messages = build_message_history(conversation)

    content_block = build_api_content_block(attachment)
    current_message = {
        "role": "user",
        "content": [
            content_block,
            {"type": "text", "text": prompt},
        ],
    }
    messages.append(current_message)

    response = client.chat.completions.create(  # type: ignore[call-overload]
        model=QWEN_MODEL,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True},
        extra_body={"modalities": ["text"]},
        timeout=30,
    )

    for chunk in response:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
