from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class MediaType(Enum):
    """Supported media types: image, audio, video."""

    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"


@dataclass
class MediaAttachment:
    """Holds media file metadata and encoded data for API submission."""

    media_type: MediaType
    file_name: str
    file_format: str
    file_size_bytes: int
    raw_bytes: bytes
    base64_data: str

    @classmethod
    def from_uploaded_file(
        cls,
        file_name: str,
        file_format: str,
        raw_bytes: bytes,
        media_type: MediaType,
        base64_data: str,
    ) -> MediaAttachment:
        """Build a MediaAttachment from uploaded file data."""
        return cls(
            media_type=media_type,
            file_name=file_name,
            file_format=file_format,
            file_size_bytes=len(raw_bytes),
            raw_bytes=raw_bytes,
            base64_data=base64_data,
        )
