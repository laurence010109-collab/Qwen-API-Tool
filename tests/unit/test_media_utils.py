from __future__ import annotations

from src.models.media import MediaType
from src.utils.media import (
    build_api_content_block,
    encode_audio_to_base64,
    encode_image_to_data_uri,
    encode_video_to_data_uri,
)


def test_encode_image_to_data_uri(sample_media_attachment):
    attachment = sample_media_attachment()
    result = encode_image_to_data_uri(attachment.raw_bytes, attachment.file_format)
    assert result.startswith("data:image/png;base64,")


def test_build_api_content_block_image(sample_media_attachment):
    attachment = sample_media_attachment()
    block = build_api_content_block(attachment)
    assert block["type"] == "image_url"
    assert "image_url" in block
    assert block["image_url"]["url"].startswith("data:image/")


def test_build_api_content_block_video(sample_media_attachment):
    attachment = sample_media_attachment(
        media_type=MediaType.VIDEO, file_name="test.mp4", file_format="mp4"
    )
    block = build_api_content_block(attachment)
    assert block["type"] == "video_url"
    assert "video_url" in block
    assert block["video_url"]["url"].startswith("data:;base64,")


def test_build_api_content_block_audio(sample_media_attachment):
    attachment = sample_media_attachment(
        media_type=MediaType.AUDIO, file_name="test.mp3", file_format="mp3"
    )
    block = build_api_content_block(attachment)
    assert block["type"] == "input_audio"
    assert "input_audio" in block
    assert "data" in block["input_audio"]
    assert "format" in block["input_audio"]
    assert block["input_audio"]["format"] == "mp3"


def test_encode_video_to_data_uri():
    raw_bytes = b"fake video bytes"
    result = encode_video_to_data_uri(raw_bytes)
    assert result.startswith("data:;base64,")


def test_encode_audio_to_base64():
    raw_bytes = b"fake audio bytes"
    result = encode_audio_to_base64(raw_bytes)
    assert not result.startswith("data:")
    assert result == "ZmFrZSBhdWRpbyBieXRlcw=="  # base64 of "fake audio bytes"
