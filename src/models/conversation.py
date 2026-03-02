from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from src.models.media import MediaAttachment


class MessageRole(Enum):
    """Role of a chat message: user or assistant."""

    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class Message:
    """Single chat message with optional media attachments and error."""

    role: MessageRole
    text: str
    media: list[MediaAttachment] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    error: str | None = None


@dataclass
class Conversation:
    """Chat conversation holding a list of messages."""

    messages: list[Message] = field(default_factory=list)
    is_processing: bool = False

    def add_user_message(
        self, text: str, media: list[MediaAttachment] | None = None
    ) -> Message:
        """Append a user message and return it."""
        message = Message(role=MessageRole.USER, text=text, media=media or [])
        self.messages.append(message)
        return message

    def add_assistant_message(self, text: str) -> Message:
        """Append an assistant message and return it."""
        message = Message(role=MessageRole.ASSISTANT, text=text)
        self.messages.append(message)
        return message

    def add_error_message(self, error_text: str) -> Message:
        """Append an error message (assistant role) and return it."""
        message = Message(role=MessageRole.ASSISTANT, text="", error=error_text)
        self.messages.append(message)
        return message
