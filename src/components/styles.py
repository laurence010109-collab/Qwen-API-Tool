from __future__ import annotations

import streamlit as st


def inject_styles() -> None:
    """Inject custom CSS for the chat UI (welcome layout, hints, chat input)."""
    st.markdown(
        """
        <style>
        .welcome-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 60vh;
            text-align: center;
        }
        .welcome-title {
            font-size: 2.5rem;
            font-weight: 600;
            margin-bottom: 1rem;
            color: #1a1a2e;
        }
        .welcome-subtitle {
            color: #666;
            font-size: 1.1rem;
            max-width: 600px;
            margin: auto;
        }
        .welcome-hints {
            margin-top: 2rem;
            display: flex;
            gap: 1rem;
            justify-content: center;
            flex-wrap: wrap;
        }
        .hint-chip {
            background: #f0f2f6;
            padding: 0.5rem 1rem;
            border-radius: 2rem;
            font-size: 0.9rem;
            color: #444;
        }
        .stChatInput {
            border-radius: 0.5rem;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
        }
        .stChatInput textarea {
            border-radius: 0.5rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
