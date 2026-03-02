# Data Model: Qwen Multimodal Chat

All entities live in `st.session_state` (in-memory, session-scoped).
No persistent storage is used.

## Entities

### MediaType (Enum)

Discriminator for the three supported modalities.

| Value | Description |
|-------|-------------|
| `IMAGE` | Image file (.png, .jpg, .jpeg, .webp) |
| `AUDIO` | Audio file (.mp3, .wav, .m4a) |
| `VIDEO` | Video file (.mp4, .mov) |

### MediaAttachment (Dataclass)

Represents a user-uploaded media file.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `media_type` | `MediaType` | Required | Discriminator for rendering and API format |
| `file_name` | `str` | Required, non-empty | Original file name from upload |
| `file_format` | `str` | Required, lowercase extension without dot | e.g. "png", "mp3", "mp4" |
| `file_size_bytes` | `int` | Required, > 0 | Raw file size before encoding |
| `raw_bytes` | `bytes` | Required | Raw file content for preview display |
| `base64_data` | `str` | Required | Base64-encoded content for API transmission |

**Validation rules**:
- `file_size_bytes` MUST NOT exceed: 10MB for IMAGE, 20MB for AUDIO, 500MB for VIDEO
- `file_format` MUST be in the allowed set for its `media_type`
- `raw_bytes` and `base64_data` are derived from the same upload; `base64_data` is ~33% larger

**Lifecycle**: Created on file upload. `raw_bytes` used for UI preview.
`base64_data` used for API call. After the API response is received
and stored, `raw_bytes` and `base64_data` MAY be cleared from the
message to reduce session state memory. The preview can be
reconstructed from `base64_data` if retained, or a placeholder shown
if cleared.

### MessageRole (Enum)

| Value | Description |
|-------|-------------|
| `USER` | Message from the human user |
| `ASSISTANT` | Response from the AI model |

### Message (Dataclass)

A single exchange unit in the conversation.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `role` | `MessageRole` | Required | Who sent this message |
| `text` | `str` | Required for ASSISTANT; required for USER alongside media | The text prompt (user) or response (assistant) |
| `media` | `MediaAttachment \| None` | Required for USER, None for ASSISTANT | The uploaded media file |
| `timestamp` | `datetime` | Required, auto-set on creation | When the message was created |
| `error` | `str \| None` | None by default | Error message if API call failed for this exchange |

**Validation rules**:
- USER messages MUST have `media` not None (no pure-text messages)
- USER messages MUST have non-empty `text` (prompt is required)
- ASSISTANT messages MUST have `media` as None
- ASSISTANT messages MUST have non-empty `text` OR non-None `error`

### Conversation (Dataclass)

A session-scoped container for the message sequence.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `messages` | `list[Message]` | Starts empty | Ordered list of user/assistant exchanges |
| `is_processing` | `bool` | Default False | True while waiting for API response |

**State transitions**:

```text
EMPTY ──[user submits media+prompt]──► PROCESSING
PROCESSING ──[API response received]──► HAS_MESSAGES
HAS_MESSAGES ──[user submits again]──► PROCESSING
PROCESSING ──[API error/timeout]──► HAS_MESSAGES (with error message)
ANY STATE ──[page refresh]──► EMPTY
```

**Invariants**:
- Messages alternate user → assistant (except when assistant has error)
- `is_processing` is True only between user submission and API response completion
- On page refresh, entire conversation is lost (session-only)

## Relationships

```text
Conversation 1 ──────► * Message
Message 1 ──────► 0..1 MediaAttachment
```

## Session State Keys

| Key | Type | Description |
|-----|------|-------------|
| `conversation` | `Conversation` | The active conversation instance |
| `processing` | `bool` | Redundant flag for UI reactivity (mirrors `conversation.is_processing`) |
