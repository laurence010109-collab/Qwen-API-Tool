from __future__ import annotations

import base64

from streamlit.runtime.uploaded_file_manager import UploadedFile

from src.models.media import MediaAttachment, MediaType
from src.utils.validators import (
    detect_media_type,
    get_size_limit_mb,
    validate_file_size,
    validate_file_type,
)


def process_uploaded_file(uploaded_file: UploadedFile) -> MediaAttachment:
    """Validate and convert a Streamlit UploadedFile into a MediaAttachment.

    Raises:
        ValueError: If format is unsupported or file exceeds size limit.
    """
    file_name = uploaded_file.name
    media_type = detect_media_type(file_name)

    if media_type is None:
        raise ValueError(
            f"Unsupported file format: {file_name}. "
            "Supported formats: PNG, JPG, JPEG, WEBP (images), "
            "MP4, MOV (videos), MP3, WAV, M4A (audio)."
        )

    raw_bytes = uploaded_file.read()
    file_size = len(raw_bytes)

    if not validate_file_size(file_size, media_type):
        limit = get_size_limit_mb(media_type)
        actual = round(file_size / (1024 * 1024), 1)
        raise ValueError(
            f"{media_type.value.capitalize()} files must be under {limit}MB. "
            f"Your file is {actual}MB."
        )

    ext = file_name.rsplit(".", 1)[-1].lower()

    if not validate_file_type(file_name, media_type):
        raise ValueError(f"Invalid file type: {file_name}")

    base64_data = base64.b64encode(raw_bytes).decode("ascii")

    return MediaAttachment.from_uploaded_file(
        file_name=file_name,
        file_format=ext,
        raw_bytes=raw_bytes,
        media_type=media_type,
        base64_data=base64_data,
    )


def process_uploaded_files(
    uploaded_files: list[UploadedFile],
) -> list[MediaAttachment]:
    """Validate and convert multiple uploaded files.

    For images, multiple files are allowed.
    For audio/video, only one file is allowed per message.

    Raises:
        ValueError: If validation fails for any file.
    """
    attachments: list[MediaAttachment] = []
    has_audio = False
    has_video = False

    for f in uploaded_files:
        attachment = process_uploaded_file(f)

        if attachment.media_type == MediaType.VIDEO:
            if has_video:
                raise ValueError("Only one video file can be uploaded per message.")
            has_video = True
        elif attachment.media_type == MediaType.AUDIO:
            if has_audio:
                raise ValueError("Only one audio file can be uploaded per message.")
            has_audio = True

        attachments.append(attachment)

    return attachments
