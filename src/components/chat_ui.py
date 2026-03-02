from __future__ import annotations

import streamlit as st

from src.models.conversation import Conversation, MessageRole
from src.models.media import MediaAttachment, MediaType


def render_conversation(conversation: Conversation) -> None:
    """Render all messages in the conversation as Streamlit chat UI."""
    for msg in conversation.messages:
        role = "user" if msg.role == MessageRole.USER else "assistant"
        with st.chat_message(role):
            if msg.role == MessageRole.USER and msg.media:
                for attachment in msg.media:
                    _render_media_preview(
                        attachment.media_type,
                        attachment.raw_bytes,
                        attachment.file_name,
                    )
            if msg.text:
                st.markdown(msg.text)
            if msg.error:
                st.error(msg.error)


def _render_media_preview(
    media_type: MediaType, raw_bytes: bytes, file_name: str
) -> None:
    """Render image, video, or audio preview in Streamlit."""
    if media_type == MediaType.IMAGE:
        st.image(raw_bytes, caption=file_name, use_container_width=True)
    elif media_type == MediaType.VIDEO:
        st.video(raw_bytes)
        st.caption(f"Video: {file_name}")
    elif media_type == MediaType.AUDIO:
        st.audio(raw_bytes)
        st.caption(f"Audio: {file_name}")
