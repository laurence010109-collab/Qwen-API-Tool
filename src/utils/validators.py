from __future__ import annotations

from src.config import (
    AUDIO_FORMATS,
    AUDIO_MAX_MB,
    BYTES_PER_MB,
    IMAGE_FORMATS,
    IMAGE_MAX_MB,
    VIDEO_FORMATS,
    VIDEO_MAX_MB,
)
from src.models.media import MediaType


def detect_media_type(file_name: str) -> MediaType | None:
    """Infer MediaType from file extension, or None if unsupported."""
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    if ext in IMAGE_FORMATS:
        return MediaType.IMAGE
    if ext in AUDIO_FORMATS:
        return MediaType.AUDIO
    if ext in VIDEO_FORMATS:
        return MediaType.VIDEO
    return None


def validate_file_type(file_name: str, media_type: MediaType) -> bool:
    """Return True if the file extension matches the expected media type."""
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    formats: frozenset[str]
    if media_type == MediaType.IMAGE:
        formats = IMAGE_FORMATS
    elif media_type == MediaType.AUDIO:
        formats = AUDIO_FORMATS
    elif media_type == MediaType.VIDEO:
        formats = VIDEO_FORMATS
    else:
        return False
    return ext in formats


def validate_file_size(size_bytes: int, media_type: MediaType) -> bool:
    """Return True if size is within the limit for the given media type."""
    limit_mb = get_size_limit_mb(media_type)
    return size_bytes <= limit_mb * BYTES_PER_MB


def get_size_limit_mb(media_type: MediaType) -> int:
    """Return the max file size in MB for the given media type.

    Raises:
        ValueError: If media_type is unsupported.
    """
    if media_type == MediaType.IMAGE:
        return IMAGE_MAX_MB
    if media_type == MediaType.AUDIO:
        return AUDIO_MAX_MB
    if media_type == MediaType.VIDEO:
        return VIDEO_MAX_MB
    raise ValueError(f"Unsupported media type: {media_type}")
