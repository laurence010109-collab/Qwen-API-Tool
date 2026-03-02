from __future__ import annotations

import openai
import streamlit as st

from src.api.qwen_client import send_multimodal_message
from src.components.chat_ui import render_conversation
from src.components.media_upload import process_uploaded_files
from src.components.styles import inject_styles
from src.models.conversation import Conversation

st.set_page_config(
    page_title="Qwen Multimodal Chat",
    page_icon="🤖",
    layout="centered",
)

inject_styles()

if "conversation" not in st.session_state:
    st.session_state.conversation = Conversation()

conversation: Conversation = st.session_state.conversation

if not conversation.messages:
    st.markdown(
        """
        <div class="welcome-container">
            <div class="welcome-title">Qwen Multimodal Chat</div>
            <div class="welcome-subtitle">
                Upload an image, audio, or video file with a text prompt
                to start a conversation with Qwen AI.
            </div>
            <div class="welcome-hints">
                <span class="hint-chip">📷 Describe an image</span>
                <span class="hint-chip">🎬 Summarize a video</span>
                <span class="hint-chip">🎵 Analyze audio</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    render_conversation(conversation)

prompt = st.chat_input(
    "Type your message and attach files...",
    accept_file="multiple",
    file_type=["png", "jpg", "jpeg", "webp", "mp4", "mov", "mp3", "wav", "aac", "amr"],
)

if prompt:
    text = prompt.text.strip()
    files = prompt.files

    if not files:
        st.warning(
            "Please attach an image, audio, or video file to send a message."
        )
    elif not text:
        st.warning("Please type a message along with your file.")
    else:
        try:
            attachments = process_uploaded_files(list(files))
        except ValueError as e:
            st.error(str(e))
            st.stop()

        conversation.add_user_message(text=text, media=attachments)

        with st.chat_message("user"):
            from src.components.chat_ui import _render_media_preview

            for att in attachments:
                _render_media_preview(att.media_type, att.raw_bytes, att.file_name)
            st.markdown(text)

        conversation.is_processing = True
        try:
            with st.chat_message("assistant"):
                response_text = st.write_stream(
                    send_multimodal_message(conversation, attachments, text)
                )
            if response_text:
                conversation.add_assistant_message(str(response_text))
            else:
                conversation.add_error_message(
                    "No response received from the AI."
                )
        except openai.APITimeoutError:
            msg = "The AI is taking too long. Please try again."
            conversation.add_error_message(msg)
            st.error(msg)
        except openai.RateLimitError:
            msg = "Too many requests. Please wait a moment."
            conversation.add_error_message(msg)
            st.error(msg)
        except openai.APIError as e:
            msg = f"API error: {e.message}" if hasattr(e, "message") else str(e)
            conversation.add_error_message(msg)
            st.error(msg)
        except Exception as e:
            msg = f"Unexpected error: {e}"
            conversation.add_error_message(msg)
            st.error(msg)
        finally:
            conversation.is_processing = False
