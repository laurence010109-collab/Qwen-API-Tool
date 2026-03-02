# Feature Specification: Qwen Multimodal Chat

**Feature Branch**: `001-qwen-multimodal-chat`
**Created**: 2026-02-28
**Status**: Draft
**Input**: User description: "Create a Qwen multimodal demo website that calls the qwen3-omni-flash model, supporting image+prompt, audio+prompt, and video+prompt inputs with a chat-style interface."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Image Analysis Chat (Priority: P1)

A user visits the website and sees a centered input area. They click
the "+" button to attach an image file (e.g., a photo of a diagram),
type a prompt such as "Describe what you see in this image," and submit.
The layout transitions: the input moves to the bottom and the
conversation appears above. The AI analyzes the image and returns a
text response displayed in the chat thread. The user can continue the
conversation by attaching another image or asking follow-up questions
about the same image.

**Why this priority**: Image-based interaction is the most common
multimodal use case and validates the core chat workflow end-to-end
(upload, preview, submit, display response, layout transition).

**Independent Test**: Can be fully tested by uploading any supported
image format with a descriptive prompt and verifying the AI returns a
contextually relevant text response displayed in chat format.

**Acceptance Scenarios**:

1. **Given** the user is on the homepage with the centered input,
   **When** they click "+" and select a `.png` image and type a prompt
   and press send, **Then** a thumbnail preview of the image appears
   in the chat, the input moves to the bottom, and an AI-generated
   text response appears in the conversation thread.
2. **Given** the user has an ongoing conversation, **When** they attach
   a new `.jpg` image with a new prompt, **Then** the new image and
   prompt appear below the previous exchange and the AI responds to
   the new image.
3. **Given** the user drags and drops a `.webp` image onto the input
   area, **Then** the image is accepted and a thumbnail preview is
   displayed before submission.
4. **Given** the user pastes an image from clipboard, **Then** the
   image is accepted and a thumbnail preview is displayed.

---

### User Story 2 - Video Content Understanding (Priority: P2)

A user attaches a video file (e.g., a short product demo clip) via
the "+" button, drag-and-drop, or paste. A video player preview
appears in the input area. The user types a prompt like "Summarize
this video" and submits. The AI processes the video and returns a
text summary displayed in the chat conversation.

**Why this priority**: Video understanding is the most compelling
multimodal capability of the qwen3-omni-flash model and a key
differentiator. It requires file size validation (500MB limit) which
is an important constraint to validate early.

**Independent Test**: Can be fully tested by uploading a short video
with a summarization prompt and verifying the AI returns a content-aware
text response.

**Acceptance Scenarios**:

1. **Given** the user is on the homepage, **When** they upload a `.mp4`
   video under 500MB and type "Summarize this video" and submit,
   **Then** a video player preview is shown in the chat, and the AI
   returns a text summary based on the video content.
2. **Given** the user attempts to upload a `.mov` video exceeding 500MB,
   **Then** the system rejects the file before upload and displays a
   clear message indicating the 500MB size limit.
3. **Given** the user drags a `.mp4` file onto the input area,
   **Then** the video is accepted and a playable preview is displayed.

---

### User Story 3 - Audio Content Processing (Priority: P3)

A user attaches an audio file (e.g., a voice recording or podcast
snippet) via the "+" button, drag-and-drop, or paste. An audio player
preview appears. The user types a prompt like "Transcribe this audio"
or "What is being discussed?" and submits. The AI processes the audio
and returns a relevant text response.

**Why this priority**: Audio processing completes the three-modality
coverage. The interaction pattern is identical to image and video,
so most of the infrastructure is already in place from P1 and P2.

**Independent Test**: Can be fully tested by uploading a supported
audio file with a descriptive prompt and verifying the AI returns a
contextually relevant text response.

**Acceptance Scenarios**:

1. **Given** the user is on the homepage, **When** they upload a `.mp3`
   audio file and type "What is being discussed in this audio?" and
   submit, **Then** an audio player preview is shown in the chat, and
   the AI returns a text response based on the audio content.
2. **Given** the user uploads a `.wav` file, **Then** the audio player
   preview works identically to `.mp3` files.
3. **Given** the user uploads an `.m4a` file via drag-and-drop,
   **Then** the file is accepted and the audio player preview is
   displayed.

---

### User Story 4 - Input Validation and Error Handling (Priority: P4)

A user attempts to submit a message without attaching any media file
(text-only). The system prevents submission and displays a clear
message indicating that at least one media attachment is required.
Similarly, if the user uploads an unsupported file format, the system
rejects it with a descriptive error.

**Why this priority**: Enforcing the "no pure text" constraint and
handling edge cases is essential for a polished user experience, but
depends on the core upload and chat flow being functional first.

**Independent Test**: Can be tested by attempting text-only submissions
and unsupported file uploads and verifying appropriate error messages.

**Acceptance Scenarios**:

1. **Given** the user types a prompt without any media attachment,
   **When** they press send, **Then** the system prevents submission
   and displays a message such as "Please attach an image, audio, or
   video file."
2. **Given** the user attempts to upload a `.pdf` file, **Then** the
   system rejects the file and displays a message listing supported
   formats.
3. **Given** the user attempts to upload a `.txt` file via
   drag-and-drop, **Then** the file is rejected with a clear error
   message.

---

### Edge Cases

- What happens when the AI model takes longer than 30 seconds to
  respond? The system MUST display a loading indicator and handle
  timeout gracefully with a user-friendly error message.
- What happens when the network connection drops mid-upload? The
  system MUST detect the failure and inform the user to retry.
- What happens when a user uploads a very small image (e.g., 1x1
  pixel)? The system MUST still attempt to process it and display
  whatever response the model returns.
- What happens when the API returns an error (rate limit, server
  error)? The system MUST display a user-friendly message without
  exposing raw error details.
- What happens when the user refreshes the page during a conversation?
  The conversation history is not persisted (session-only); a fresh
  input screen is shown.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST accept image uploads in `.png`, `.jpg`,
  `.jpeg`, and `.webp` formats and display a thumbnail preview.
- **FR-002**: System MUST accept audio uploads in `.mp3`, `.wav`, and
  `.m4a` formats and display a playable audio player preview.
- **FR-003**: System MUST accept video uploads in `.mp4` and `.mov`
  formats and display a playable video player preview.
- **FR-004**: System MUST enforce a 500MB file size limit for video
  uploads, validated on the client side before transmission, with a
  clear user-facing error message on violation.
- **FR-005**: System MUST support click-to-select and drag-and-drop
  upload methods for all media types. Clipboard paste SHOULD be
  supported where the underlying framework allows it (documented as a
  known Streamlit limitation in plan.md Complexity Tracking).
- **FR-006**: System MUST reject submissions that contain only text
  without any media attachment, displaying a descriptive prompt to
  attach a file.
- **FR-007**: System MUST send the media file and text prompt to the
  Qwen qwen3-omni-flash model and display the model's text response
  in a chat conversation thread.
- **FR-008**: The homepage MUST display a centered input area. After
  the first submission, the layout MUST transition so the input is
  fixed at the bottom and the conversation scrolls above.
- **FR-009**: System MUST display a loading indicator within 100ms of
  submission while waiting for the AI model response.
- **FR-010**: System MUST handle API errors and timeouts gracefully,
  displaying user-friendly error messages without exposing technical
  details.
- **FR-011**: System MUST reject unsupported file formats with a
  message listing the accepted formats.
- **FR-012**: System MUST route all AI model API calls through a
  server-side proxy to keep API keys secure and never expose them to
  the browser.

### Key Entities

- **Conversation**: A session-scoped sequence of user-AI message
  exchanges. Contains an ordered list of messages. Not persisted
  across page refreshes.
- **Message**: A single exchange unit within a conversation. Can be
  from the user (containing media + text prompt) or from the AI
  (containing text response). User messages include a media
  attachment reference and prompt text.
- **Media Attachment**: A file uploaded by the user. Has a type
  (image, audio, or video), file format, file size, and a preview
  representation (thumbnail, audio player, or video player).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can complete a full multimodal interaction (attach
  media, type prompt, receive AI response) within 10 seconds of user
  action time (excluding model inference wait).
- **SC-002**: 95% of first-time users successfully complete their
  first multimodal query without encountering a confusing error or
  needing external help.
- **SC-003**: All three upload methods (click, drag-and-drop, paste)
  work consistently across the three media types for a total of 9
  functional combinations.
- **SC-004**: Users receive clear, actionable feedback for every
  error scenario (unsupported format, oversized file, text-only
  submission, API timeout) within 200ms of the triggering action.
- **SC-005**: The page loads and is interactive within 2 seconds on
  a standard 4G connection.
- **SC-006**: The chat interface maintains a consistent visual
  experience across image, audio, and video interactions -- users
  do not need to learn different workflows for different media types.

## Assumptions

- Conversation history is session-only and not persisted to any
  storage. Refreshing the page starts a fresh session.
- The Qwen qwen3-omni-flash model API is available via the
  DashScope-compatible endpoint and supports image, audio, and video
  inputs in a single unified API.
- File size limits for images (10MB) and audio (20MB) follow
  reasonable defaults. Only video has an explicitly stated 500MB limit.
- The application targets modern browsers (Chrome, Firefox, Safari,
  Edge -- latest 2 versions).
- No user authentication or account system is required.
- The interface language matches the user's input language (Chinese
  and English supported by the model).
