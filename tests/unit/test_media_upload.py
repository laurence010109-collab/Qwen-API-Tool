from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.components.media_upload import process_uploaded_file
from src.config import BYTES_PER_MB, IMAGE_MAX_MB


def test_process_uploaded_file_unsupported_format():
    mock_file = MagicMock()
    mock_file.name = "document.pdf"
    mock_file.read.return_value = b"fake pdf content"

    with pytest.raises(ValueError) as exc_info:
        process_uploaded_file(mock_file)

    assert "Supported formats" in str(exc_info.value)


def test_process_uploaded_file_oversized():
    mock_file = MagicMock()
    mock_file.name = "large.png"
    mock_file.read.return_value = b"\x89PNG\r\n\x1a\n" + b"\x00" * (IMAGE_MAX_MB * BYTES_PER_MB)

    with pytest.raises(ValueError) as exc_info:
        process_uploaded_file(mock_file)

    assert "must be under" in str(exc_info.value)
