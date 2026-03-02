from __future__ import annotations

from collections.abc import Generator
from typing import Any

from openai import OpenAI

from src.config import DASHSCOPE_API_KEY, QWEN_API_ENDPOINT, QWEN_MODEL
from src.models.conversation import Conversation
from src.models.media import MediaAttachment, MediaType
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
            if msg.media:
                tags = _build_media_tags(msg.media)
                history.append({"role": "user", "content": f"{tags} {msg.text}"})
            else:
                history.append({"role": "user", "content": msg.text})
        else:
            if msg.error:
                continue
            history.append({"role": "assistant", "content": msg.text})
    return history


def _build_media_tags(media_list: list[MediaAttachment]) -> str:
    """Build text tags like '[Image x2]' for historical messages."""
    counts: dict[str, int] = {}
    for m in media_list:
        label = m.media_type.value.capitalize()
        counts[label] = counts.get(label, 0) + 1

    parts = []
    for label, count in counts.items():
        if count == 1:
            parts.append(f"[{label}]")
        else:
            parts.append(f"[{label} x{count}]")
    return " ".join(parts)


def send_multimodal_message(
    conversation: Conversation,
    attachments: list[MediaAttachment],
    prompt: str,
) -> Generator[str, None, None]:
    """Stream a multimodal request to Qwen and yield response text chunks."""
    client = _create_client()

    messages = build_message_history(conversation)

    content: list[dict[str, Any]] = [
        build_api_content_block(att) for att in attachments
    ]
    content.append({"type": "text", "text": prompt})

    messages.append({"role": "user", "content": content})

    response = client.chat.completions.create(  # type: ignore[call-overload]
        model=QWEN_MODEL,
        messages=messages,  # type: ignore[arg-type]
        stream=True,
        stream_options={"include_usage": True},
        modalities=["text"],
        timeout=30,
    )

    for chunk in response:
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
