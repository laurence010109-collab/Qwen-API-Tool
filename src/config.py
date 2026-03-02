"""Configuration for Qwen Multimodal Chat (API keys, endpoints, limits)."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

DASHSCOPE_API_KEY: str = os.getenv("DASHSCOPE_API_KEY", "")
QWEN_API_ENDPOINT: str = os.getenv(
    "QWEN_API_ENDPOINT",
    "https://dashscope.aliyuncs.com/compatible-mode/v1",
)
QWEN_MODEL: str = os.getenv("QWEN_MODEL", "qwen3-omni-flash")

# DashScope enforces a 10MB limit per data-uri item in API requests.
# Base64 encoding adds ~33% overhead, so raw files must be ≤ 7MB.
# For larger files, the API requires an HTTPS URL instead of inline base64.
DATA_URI_MAX_BYTES: int = 10 * 1024 * 1024

IMAGE_MAX_MB: int = 7
AUDIO_MAX_MB: int = 7
VIDEO_MAX_MB: int = 7

IMAGE_FORMATS: frozenset[str] = frozenset({"png", "jpg", "jpeg", "webp"})
AUDIO_FORMATS: frozenset[str] = frozenset({"mp3", "wav", "aac", "amr"})
VIDEO_FORMATS: frozenset[str] = frozenset({"mp4", "mov"})

BYTES_PER_MB: int = 1024 * 1024
