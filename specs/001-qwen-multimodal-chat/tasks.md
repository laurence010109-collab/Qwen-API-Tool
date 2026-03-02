---

description: "Task list for Qwen Multimodal Chat feature implementation"
---

# Tasks: Qwen Multimodal Chat

**Input**: Design documents from `/specs/001-qwen-multimodal-chat/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/dashscope-api.md

**Tests**: Constitution Principle II mandates unit tests (80% coverage for service/utility modules) and at least one integration test per user-facing feature. Test tasks are included per-story.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- `app.py` at repository root (Streamlit entry point)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, directory structure, and dependency management

- [x] T001 Create project directory structure with all `__init__.py` files per plan.md: `src/`, `src/api/`, `src/components/`, `src/models/`, `src/utils/`, `tests/`, `tests/unit/`, `tests/integration/`; create `tests/conftest.py` with shared fixtures (mock OpenAI client, sample MediaAttachment factory, sample Conversation factory)
- [x] T002 Create requirements.txt with pinned dependencies: `streamlit>=1.45`, `openai>=1.52.0`, `python-dotenv`, `pytest`, `pytest-cov`, `pytest-mock`, `ruff`, `mypy`
- [x] T003 [P] Create pyproject.toml with Ruff linting/formatting rules, mypy strict mode config, and pytest settings (testpaths, coverage source)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data models, configuration, and shared styling that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Implement configuration module in src/config.py: load `DASHSCOPE_API_KEY`, `QWEN_API_ENDPOINT`, `QWEN_MODEL` from environment using python-dotenv; define file size limit constants (IMAGE_MAX_MB=10, AUDIO_MAX_MB=20, VIDEO_MAX_MB=500) and allowed format sets per MediaType
- [x] T005 [P] Implement MediaType enum and MediaAttachment dataclass in src/models/media.py per data-model.md: fields `media_type`, `file_name`, `file_format`, `file_size_bytes`, `raw_bytes`, `base64_data`; include factory method `from_uploaded_file(file, media_type)`
- [x] T006 [P] Implement MessageRole enum, Message dataclass, and Conversation dataclass in src/models/conversation.py per data-model.md: Message fields `role`, `text`, `media`, `timestamp`, `error`; Conversation fields `messages`, `is_processing`; include `add_user_message()` and `add_assistant_message()` methods
- [x] T007 [P] Implement CSS styles module in src/components/styles.py: centered welcome layout (flexbox vertical centering), chat container styling, media preview sizing, and loading indicator styles; expose a `inject_styles()` function using `st.markdown(unsafe_allow_html=True)`
- [x] T008 [P] Create .env.example at repository root with template variables: `DASHSCOPE_API_KEY=sk-your-key-here`, `QWEN_API_ENDPOINT=https://dashscope.aliyuncs.com/compatible-mode/v1`, `QWEN_MODEL=qwen3-omni-flash`

**Checkpoint**: Foundation ready — data models, config, and styles are in place. User story implementation can now begin.

---

## Phase 3: User Story 1 — Image Analysis Chat (Priority: P1) 🎯 MVP

**Goal**: Users can upload an image with a text prompt, see an image preview in the chat, and receive an AI text response via streaming. The layout transitions from a centered welcome to a bottom-fixed chat layout.

**Independent Test**: Upload any supported image format (.png, .jpg, .jpeg, .webp) with a descriptive prompt and verify the AI returns a contextually relevant response displayed in chat format.

### Implementation for User Story 1

- [x] T009 [US1] Implement file validation functions in src/utils/validators.py: `validate_file_type(file_name, media_type) -> bool`, `validate_file_size(size_bytes, media_type) -> bool`, `detect_media_type(file_name) -> MediaType | None`; support image formats (.png, .jpg, .jpeg, .webp) with 10MB limit; raise `ValueError` with descriptive message on failure
- [x] T010 [P] [US1] Implement media encoding utilities in src/utils/media.py: `encode_image_to_data_uri(raw_bytes, file_format) -> str` producing `data:image/{format};base64,{data}`; `build_api_content_block(attachment: MediaAttachment) -> dict` returning the `image_url` typed content dict per contracts/dashscope-api.md
- [x] T011 [US1] Implement DashScope API client in src/api/qwen_client.py: initialize OpenAI client with endpoint/key from config; implement `send_multimodal_message(conversation, attachment, prompt) -> Generator[str, None, None]` that builds the messages array with image content block, calls `client.chat.completions.create(stream=True, modalities=["text"])`, and yields text chunks from `delta.content`; set 30s timeout
- [x] T012 [US1] Implement media upload handler in src/components/media_upload.py: `process_uploaded_file(uploaded_file) -> MediaAttachment` that detects media type, validates file type and size, reads bytes, encodes to base64, and constructs MediaAttachment; initially supports image files only
- [x] T013 [US1] Implement chat UI display component in src/components/chat_ui.py: `render_conversation(conversation)` that iterates messages and renders each in `st.chat_message(role)`; for user messages with image media, display `st.image(raw_bytes)` thumbnail followed by prompt text; for assistant messages, display text response; for error messages, display `st.error()`
- [x] T014 [US1] Implement main application entry point in app.py: configure `st.set_page_config()`; inject CSS styles; initialize `st.session_state.conversation` as Conversation instance; render centered welcome UI when conversation is empty (title, description, usage hints); render conversation when messages exist; place `st.chat_input(accept_file=True, file_type=["png","jpg","jpeg","webp"])` at bottom
- [x] T015 [US1] Wire submission flow in app.py: on chat_input submission with file — call `process_uploaded_file()`, add user message to conversation, render user message, call `send_multimodal_message()`, display streaming response via `st.write_stream()` inside `st.chat_message("assistant")`, store completed response as assistant message in conversation
- [x] T016 [US1] Implement multi-turn conversation history formatting in src/api/qwen_client.py: `build_message_history(conversation) -> list[dict]` that converts previous user messages to text-only format `{"role": "user", "content": "[Image] <prompt>"}` and assistant messages to `{"role": "assistant", "content": "<text>"}` per contracts/dashscope-api.md multi-turn section; only include media in the latest user message

### Tests for User Story 1

- [x] T017 [P] [US1] Unit tests for validators in tests/unit/test_validators.py: test `detect_media_type()` returns IMAGE for .png/.jpg/.jpeg/.webp and None for unsupported; test `validate_file_size()` passes at 10MB and fails at 10.1MB for IMAGE; test `validate_file_type()` accepts valid and rejects invalid extensions
- [x] T018 [P] [US1] Unit tests for media encoding and API client in tests/unit/test_media_utils.py and tests/unit/test_qwen_client.py: test `encode_image_to_data_uri()` produces correct `data:image/png;base64,...` format; test `build_api_content_block()` returns `image_url` typed dict; test `build_message_history()` converts previous messages to text-only format; mock OpenAI client in `send_multimodal_message()` and verify it yields text chunks
- [x] T019 [US1] Integration test for image chat flow in tests/integration/test_chat_flow.py: mock the OpenAI streaming response; test full flow from `process_uploaded_file()` with a sample .png → `send_multimodal_message()` → verify conversation state has user message with IMAGE media and assistant message with response text

**Checkpoint**: At this point, users can upload images with prompts and receive AI responses in a chat interface. The MVP is functional, independently testable, and has test coverage.

---

## Phase 4: User Story 2 — Video Content Understanding (Priority: P2)

**Goal**: Users can upload video files (.mp4, .mov) with a text prompt, see a video player preview in the chat, and receive AI analysis. Videos exceeding 500MB are rejected with a clear error.

**Independent Test**: Upload a short .mp4 video under 500MB with a summarization prompt and verify the AI returns a content-aware text response.

### Implementation for User Story 2

- [x] T020 [P] [US2] Add video format validation (.mp4, .mov) and 500MB size limit check in src/utils/validators.py: extend `detect_media_type()` to recognize video extensions; add VIDEO format set and size limit to validation functions
- [x] T021 [P] [US2] Add video base64 encoding in src/utils/media.py: `encode_video_to_data_uri(raw_bytes) -> str` producing `data:;base64,{data}`; extend `build_api_content_block()` to return `video_url` typed content dict for VIDEO media type per contracts/dashscope-api.md
- [x] T022 [US2] Extend `send_multimodal_message()` in src/api/qwen_client.py to handle VIDEO media type by using the video_url content block; extend `build_message_history()` to format previous video messages as `"[Video] <prompt>"`
- [x] T023 [US2] Add video player preview in src/components/chat_ui.py: extend `render_conversation()` to display `st.video(raw_bytes)` for VIDEO media type; extend file_type list in app.py `st.chat_input()` to include "mp4" and "mov"; extend `process_uploaded_file()` in src/components/media_upload.py for video

### Tests for User Story 2

- [x] T024 [P] [US2] Unit tests for video validation and encoding in tests/unit/test_validators.py and tests/unit/test_media_utils.py: test `detect_media_type()` returns VIDEO for .mp4/.mov; test `validate_file_size()` fails at 50.1MB for VIDEO; test `encode_video_to_data_uri()` produces `data:;base64,...`; test `build_api_content_block()` returns `video_url` typed dict

**Checkpoint**: At this point, both image and video uploads work independently. Users can upload videos, see a player preview, and receive AI responses about video content.

---

## Phase 5: User Story 3 — Audio Content Processing (Priority: P3)

**Goal**: Users can upload audio files (.mp3, .wav, .m4a) with a text prompt, see an audio player preview in the chat, and receive AI analysis.

**Independent Test**: Upload a supported audio file with a descriptive prompt and verify the AI returns a contextually relevant text response.

### Implementation for User Story 3

- [x] T025 [P] [US3] Add audio format validation (.mp3, .wav, .m4a) and 20MB size limit check in src/utils/validators.py: extend `detect_media_type()` to recognize audio extensions; add AUDIO format set and size limit to validation functions
- [x] T026 [P] [US3] Add audio base64 encoding in src/utils/media.py: `encode_audio_to_base64(raw_bytes) -> str` producing raw base64 string; extend `build_api_content_block()` to return `input_audio` typed content dict with `data` and `format` fields per contracts/dashscope-api.md
- [x] T027 [US3] Extend `send_multimodal_message()` in src/api/qwen_client.py to handle AUDIO media type by using the input_audio content block; extend `build_message_history()` to format previous audio messages as `"[Audio] <prompt>"`
- [x] T028 [US3] Add audio player preview in src/components/chat_ui.py: extend `render_conversation()` to display `st.audio(raw_bytes)` for AUDIO media type; extend file_type list in app.py `st.chat_input()` to include "mp3", "wav", and "m4a"; extend `process_uploaded_file()` in src/components/media_upload.py for audio

### Tests for User Story 3

- [x] T029 [P] [US3] Unit tests for audio validation and encoding in tests/unit/test_validators.py and tests/unit/test_media_utils.py: test `detect_media_type()` returns AUDIO for .mp3/.wav/.m4a; test `validate_file_size()` fails at 20.1MB for AUDIO; test `encode_audio_to_base64()` produces raw base64 string; test `build_api_content_block()` returns `input_audio` typed dict with `data` and `format` fields

**Checkpoint**: All three media types (image, audio, video) now work independently. The full multimodal capability is functional.

---

## Phase 6: User Story 4 — Input Validation & Error Handling (Priority: P4)

**Goal**: Users receive clear, actionable error messages for every invalid action: pure-text submissions, unsupported file formats, oversized files, API errors, and timeouts.

**Independent Test**: Attempt text-only submissions and unsupported file uploads and verify appropriate error messages appear within 200ms.

### Implementation for User Story 4

- [x] T030 [US4] Implement pure-text submission prevention in app.py: detect when `st.chat_input` returns text without a file attachment; display `st.warning("Please attach an image, audio, or video file to send a message.")` and skip API call
- [x] T031 [US4] Implement unsupported file format rejection in src/components/media_upload.py: when `detect_media_type()` returns None, raise `ValueError` listing all supported formats; catch in app.py and display via `st.error()` with the format list
- [x] T032 [US4] Implement comprehensive API error handling in app.py: wrap `send_multimodal_message()` call in try/except catching `openai.APITimeoutError` ("The AI is taking too long. Please try again."), `openai.RateLimitError` ("Too many requests. Please wait a moment."), `openai.APIError` (generic friendly message); store error in Message.error field; display via `st.error()` in chat
- [x] T033 [US4] Implement file size exceeded error feedback in src/components/media_upload.py: when `validate_file_size()` fails, raise `ValueError` with message including the specific limit (e.g., "Video files must be under 500MB. Your file is 510MB."); catch in app.py and display via `st.error()`

### Tests for User Story 4

- [x] T034 [P] [US4] Unit tests for error handling in tests/unit/test_validators.py: test `detect_media_type()` returns None for .pdf/.txt/.doc; test `validate_file_size()` error message includes the specific limit and actual size; test `process_uploaded_file()` raises `ValueError` for unsupported formats
- [x] T035 [US4] Integration test for error scenarios in tests/integration/test_chat_flow.py: mock OpenAI to raise `APITimeoutError` and verify conversation gets error message "The AI is taking too long"; mock `RateLimitError` and verify friendly message; test that text-only input (no file) does not create a message in conversation

**Checkpoint**: All error scenarios produce clear, user-friendly messages. No raw errors or stack traces are exposed.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Code quality, accessibility, documentation, and end-to-end validation

- [x] T036 [P] Add Google-style docstrings to all public functions and classes across src/ modules
- [x] T037 [P] Run `ruff check src/ app.py` and `ruff format src/ app.py` — fix all lint and formatting violations
- [x] T038 [P] Verify accessibility compliance in src/components/styles.py and src/components/chat_ui.py: ensure all custom CSS meets WCAG 2.1 AA color contrast ratios (minimum 4.5:1 for text); verify media previews rendered via st.image/st.audio/st.video have descriptive `caption` parameters for screen readers; verify st.chat_input and all interactive elements are keyboard navigable (Streamlit native widgets handle this by default — verify no custom HTML breaks it)
- [x] T039 [P] Run `mypy src/` — fix all type errors; ensure all function signatures have type annotations
- [x] T040 Run `pytest tests/ -v --cov=src --cov-report=term-missing --cov-fail-under=80` — verify 80% line coverage for src/ modules per constitution Principle II.2
- [x] T041 Validate application end-to-end against specs/001-qwen-multimodal-chat/quickstart.md: run `streamlit run app.py`, test image upload, video upload, audio upload, pure-text rejection, and oversized file rejection

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational (Phase 2) — delivers MVP
- **User Story 2 (Phase 4)**: Depends on Foundational (Phase 2) — can run in parallel with US1 but shares files, recommended sequential after US1
- **User Story 3 (Phase 5)**: Depends on Foundational (Phase 2) — can run in parallel with US1/US2 but shares files, recommended sequential after US2
- **User Story 4 (Phase 6)**: Depends on US1 at minimum (needs working upload/chat flow to test errors against)
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Phase 2 — no dependencies on other stories. Creates the core modules that US2/US3 extend.
- **User Story 2 (P2)**: Can start after Phase 2 — extends modules created in US1. Recommended to run after US1 for simplicity since tasks modify the same files.
- **User Story 3 (P3)**: Can start after Phase 2 — extends modules created in US1. Recommended to run after US2.
- **User Story 4 (P4)**: Depends on US1 — needs working upload + chat flow to implement error handling against.

### Within Each User Story

- Validators and encoding utilities before API client (models → utils → api)
- API client before UI components (api → components)
- Components before app.py wiring (components → app.py)
- Implementation tasks before test tasks within each story
- Each [P] task within a story can run in parallel with other [P] tasks in the same story

### Parallel Opportunities

- T002 and T003 can run in parallel (different files in Phase 1)
- T005, T006, T007, T008 can run in parallel (different files in Phase 2)
- T009 and T010 can run in parallel within US1 (validators.py and media.py)
- T017 and T018 can run in parallel within US1 tests (different test files)
- T020 and T021 can run in parallel within US2
- T025 and T026 can run in parallel within US3
- T036, T037, T038, T039 can run in parallel (independent quality checks in Polish)

---

## Parallel Example: User Story 1

```bash
# Launch validator and encoder together (different files):
Task T009: "Implement file validation in src/utils/validators.py"
Task T010: "Implement media encoding in src/utils/media.py"

# Then sequentially:
Task T011: "Implement API client in src/api/qwen_client.py" (depends on T009, T010)
Task T012: "Implement media upload handler in src/components/media_upload.py" (depends on T009, T010)
Task T013: "Implement chat UI in src/components/chat_ui.py"
Task T014: "Implement app.py main flow" (depends on T011-T013)
Task T015: "Wire submission flow in app.py" (depends on T014)
Task T016: "Implement multi-turn history" (depends on T011)

# Then tests in parallel:
Task T017: "Unit tests for validators in tests/unit/test_validators.py"
Task T018: "Unit tests for encoding + API client in tests/unit/test_media_utils.py, tests/unit/test_qwen_client.py"

# Then integration test:
Task T019: "Integration test for image chat flow in tests/integration/test_chat_flow.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (Image Analysis Chat + Tests)
4. **STOP and VALIDATE**: Upload an image, type a prompt, verify AI response; run `pytest tests/ -v`
5. Deploy/demo if ready — image chat works end-to-end with test coverage

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 + Tests → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 + Tests → Test video upload → Deploy/Demo
4. Add User Story 3 + Tests → Test audio upload → Deploy/Demo
5. Add User Story 4 + Tests → Test all error scenarios → Deploy/Demo
6. Polish → Lint, type check, accessibility, coverage gate, final validation

### Recommended Sequential Order

Since US2/US3/US4 all modify files created in US1, the recommended execution order for a single developer is:

```text
Phase 1 → Phase 2 → Phase 3 (US1/MVP + Tests) → Phase 4 (US2 + Tests) → Phase 5 (US3 + Tests) → Phase 6 (US4 + Tests) → Phase 7 (Polish)
```

---

## Notes

- [P] tasks = different files, no dependencies on incomplete tasks in the same phase
- [Story] label maps task to specific user story for traceability
- Each user story is independently completable and testable
- US2 and US3 follow the same pattern as US1: validators → encoding → API → UI → app.py → tests
- Tests follow implementation within each story phase per constitution Principle II
- Commit after each task or logical group of tasks
- Stop at any checkpoint to validate the story independently
