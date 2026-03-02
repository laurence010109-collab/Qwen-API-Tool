from __future__ import annotations

import base64

from src.models.media import MediaAttachment, MediaType


def encode_image_to_data_uri(raw_bytes: bytes, file_format: str) -> str:
    """Encode image bytes as a data URI (data:image/...;base64,...)."""
    b64 = base64.b64encode(raw_bytes).decode("ascii")
    return f"data:image/{file_format};base64,{b64}"


def encode_video_to_data_uri(raw_bytes: bytes) -> str:
    """Encode video bytes as a base64 data URI."""
    b64 = base64.b64encode(raw_bytes).decode("ascii")
    return f"data:;base64,{b64}"


def encode_audio_to_data_uri(raw_bytes: bytes) -> str:
    """Encode audio bytes as a data URI (data:;base64,...)."""
    b64 = base64.b64encode(raw_bytes).decode("ascii")
    return f"data:;base64,{b64}"


def build_api_content_block(attachment: MediaAttachment) -> dict[str, object]:
    """Build an API content block (image_url, video_url, or input_audio) for the attachment.

    Raises:
        ValueError: If media type is unsupported.
    """
    if attachment.media_type == MediaType.IMAGE:
        data_uri = encode_image_to_data_uri(attachment.raw_bytes, attachment.file_format)
        return {"type": "image_url", "image_url": {"url": data_uri}}
    elif attachment.media_type == MediaType.VIDEO:
        data_uri = encode_video_to_data_uri(attachment.raw_bytes)
        return {"type": "video_url", "video_url": {"url": data_uri}}
    elif attachment.media_type == MediaType.AUDIO:
        data_uri = encode_audio_to_data_uri(attachment.raw_bytes)
        return {
            "type": "input_audio",
            "input_audio": {"data": data_uri, "format": attachment.file_format},
        }
    else:
        raise ValueError(f"Unsupported media type: {attachment.media_type}")
