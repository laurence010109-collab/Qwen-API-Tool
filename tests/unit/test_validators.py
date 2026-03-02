from __future__ import annotations

from src.config import (
    AUDIO_MAX_MB,
    BYTES_PER_MB,
    IMAGE_MAX_MB,
    VIDEO_MAX_MB,
)
from src.models.media import MediaType
from src.utils.validators import (
    detect_media_type,
    get_size_limit_mb,
    validate_file_size,
    validate_file_type,
)


def test_detect_media_type_image_formats():
    assert detect_media_type("photo.png") == MediaType.IMAGE
    assert detect_media_type("photo.jpg") == MediaType.IMAGE
    assert detect_media_type("photo.jpeg") == MediaType.IMAGE
    assert detect_media_type("photo.webp") == MediaType.IMAGE


def test_detect_media_type_unsupported():
    assert detect_media_type("doc.pdf") is None
    assert detect_media_type("readme.txt") is None
    assert detect_media_type("report.doc") is None


def test_detect_media_type_no_extension():
    assert detect_media_type("noextension") is None


def test_validate_file_size_image_at_limit():
    size = IMAGE_MAX_MB * BYTES_PER_MB
    assert validate_file_size(size, MediaType.IMAGE) is True


def test_validate_file_size_image_over_limit():
    size = IMAGE_MAX_MB * BYTES_PER_MB + 1
    assert validate_file_size(size, MediaType.IMAGE) is False


def test_validate_file_type_valid_image():
    assert validate_file_type("test.png", MediaType.IMAGE) is True


def test_validate_file_type_invalid():
    assert validate_file_type("video.mp4", MediaType.IMAGE) is False


def test_detect_media_type_video_formats():
    assert detect_media_type("clip.mp4") == MediaType.VIDEO
    assert detect_media_type("clip.mov") == MediaType.VIDEO


def test_validate_file_size_video_over_limit():
    size = VIDEO_MAX_MB * BYTES_PER_MB + 1
    assert validate_file_size(size, MediaType.VIDEO) is False


def test_detect_media_type_audio_formats():
    assert detect_media_type("sound.mp3") == MediaType.AUDIO
    assert detect_media_type("sound.wav") == MediaType.AUDIO
    assert detect_media_type("sound.m4a") == MediaType.AUDIO


def test_validate_file_size_audio_over_limit():
    size = AUDIO_MAX_MB * BYTES_PER_MB + 1
    assert validate_file_size(size, MediaType.AUDIO) is False


def test_detect_media_type_returns_none_for_documents():
    assert detect_media_type("doc.pdf") is None
    assert detect_media_type("readme.txt") is None
    assert detect_media_type("report.doc") is None


def test_validate_file_size_includes_limit_info():
    assert get_size_limit_mb(MediaType.IMAGE) == IMAGE_MAX_MB
    assert get_size_limit_mb(MediaType.AUDIO) == AUDIO_MAX_MB
    assert get_size_limit_mb(MediaType.VIDEO) == VIDEO_MAX_MB
