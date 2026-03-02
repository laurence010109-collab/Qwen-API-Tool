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

IMAGE_MAX_MB: int = 10
AUDIO_MAX_MB: int = 20
VIDEO_MAX_MB: int = 500

IMAGE_FORMATS: frozenset[str] = frozenset({"png", "jpg", "jpeg", "webp"})
AUDIO_FORMATS: frozenset[str] = frozenset({"mp3", "wav", "m4a"})
VIDEO_FORMATS: frozenset[str] = frozenset({"mp4", "mov"})

BYTES_PER_MB: int = 1024 * 1024
