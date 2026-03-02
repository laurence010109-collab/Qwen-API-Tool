# Research: Qwen Multimodal Chat

## R1: DashScope API Multimodal Input Format

**Decision**: Use the OpenAI-compatible chat completions endpoint with
content arrays containing typed objects for each modality.

**Rationale**: The DashScope API follows the OpenAI protocol exactly.
The qwen3-omni-flash model requires `stream=True` on all requests.
Each `user` message `content` array can contain text plus ONE other
modality (image, audio, or video) -- not multiple modalities in a
single message.

**Input format per modality**:

- **Image**: `{"type": "image_url", "image_url": {"url": "<url-or-data-uri>"}}`
  - Supports public URLs or `data:image/<fmt>;base64,<data>`
  - Max 10MB per image, min 10x10px, max aspect ratio 200:1

- **Audio**: `{"type": "input_audio", "input_audio": {"data": "<url-or-base64>", "format": "<fmt>"}}`
  - Supports public URLs or raw base64 data
  - Formats: AMR, WAV, 3GP, AAC, MP3
  - Max 100MB, max 20 minutes for qwen3-omni-flash

- **Video file**: `{"type": "video_url", "video_url": {"url": "<url-or-data-uri>"}}`
  - Supports public URLs or `data:;base64,<data>`
  - Formats: MP4, AVI, MKV, MOV, FLV, WMV
  - Only one video per message
  - Model can also understand audio in the video file

- **Video as image list**: `{"type": "video", "video": ["<url1>", "<url2>", ...]}`
  - 2-128 images for qwen3-omni-flash
  - Does not include audio understanding

**Output configuration**:
- `modalities=["text"]` (default): formal written response
- `modalities=["text", "audio"]`: conversational style with audio
- For this project: use `["text"]` only (text response sufficient)

**Alternatives considered**:
- DashScope native SDK: More complex, less community support, no advantage over OpenAI-compatible mode
- Direct HTTP requests: More boilerplate; OpenAI SDK handles streaming parsing

## R2: Streamlit Chat + File Upload Architecture

**Decision**: Use Streamlit's native `st.chat_input()` with
`accept_file=True` for the combined text + file input experience,
plus `st.chat_message()` for conversation display.

**Rationale**: As of Streamlit 1.45+, `st.chat_input()` natively
supports file uploads via the `accept_file` parameter. This provides
click-to-select and drag-and-drop in a single unified widget. No
third-party components are needed for core functionality.

**Key Streamlit APIs**:
- `st.chat_input(accept_file=True, file_type=[...])`: combined text + file input
- `st.chat_message("user")` / `st.chat_message("assistant")`: message bubbles
- `st.image(data)`: display image thumbnail in chat
- `st.audio(data)`: display audio player in chat
- `st.video(data)`: display video player in chat
- `st.session_state`: conversation persistence within session
- `st.spinner()` / `st.status()`: loading indicators

**Layout transition** (centered → bottom):
- Streamlit's `st.chat_input` is always fixed at the bottom
- For the "centered" initial state: use conditional rendering with
  `st.empty()` containers and CSS flexbox centering when no messages
  exist in session state
- After first message: standard Streamlit chat layout takes over

**Upload method coverage**:
- Click-to-select: native via `st.chat_input(accept_file=True)`
- Drag-and-drop: native via `st.chat_input(accept_file=True)`
- Clipboard paste: partially supported depending on browser/Streamlit
  version. Not guaranteed for all media types. Documented as known
  limitation.

**Alternatives considered**:
- `st-chat-input-multimodal` third-party: adds clipboard paste for
  images but introduces external dependency with low download count.
  Rejected per constitution dependency policy.
- `st.file_uploader` + separate `st.chat_input`: two separate widgets,
  less cohesive UX. Rejected for UX consistency.
- Gradio: alternative to Streamlit with better multimodal chat support
  but user explicitly requested Streamlit.

## R3: Media Encoding Strategy

**Decision**: Encode uploaded files as base64 data URIs for
transmission to the DashScope API. No intermediate file storage.

**Rationale**: Streamlit's `UploadedFile` objects provide `.read()`
for raw bytes. Converting to base64 data URIs is the simplest path
since the API accepts them directly. No need to host files at public
URLs or manage temporary file storage.

**Encoding per modality**:
- Image: `data:image/{format};base64,{base64_data}`
- Audio: raw base64 string (API accepts it in the `data` field)
- Video: `data:;base64,{base64_data}`

**File size validation** (client-side, before encoding):
- Image: ≤ 10MB (API limit)
- Audio: ≤ 20MB (spec default; API allows up to 100MB)
- Video: ≤ 500MB (spec requirement)

**Memory consideration**: Base64 encoding increases size by ~33%.
A 500MB video becomes ~667MB in base64. Streamlit's default
`maxUploadSize` is 200MB. Session state should clear media bytes
after API call to prevent memory accumulation.

**Alternatives considered**:
- Upload to cloud storage (OSS) and send URL: adds complexity,
  requires additional credentials, overkill for a demo app
- Stream file directly: OpenAI SDK does not support file streaming
  for chat completions, must send as inline content

## R4: Streaming Response Handling

**Decision**: Use the OpenAI SDK's streaming iterator to collect
text chunks and display them progressively in the Streamlit UI.

**Rationale**: qwen3-omni-flash mandates `stream=True`. The OpenAI
SDK returns an iterator of `ChatCompletionChunk` objects. Text content
arrives in `chunk.choices[0].delta.content`. We collect and display
progressively using `st.write_stream()` or manual chunk accumulation
in a `st.chat_message("assistant")` context.

**Implementation approach**:
1. Create a generator function that yields text chunks from the
   streaming response
2. Use `st.write_stream(generator)` inside a `st.chat_message`
   block for progressive display
3. After stream completes, store the full response text in
   `st.session_state` conversation history

**Error handling**:
- Wrap API call in try/except for `openai.APIError`, `openai.APITimeoutError`
- Set `timeout=30` on the OpenAI client
- Display user-friendly error via `st.error()` without raw details

**Alternatives considered**:
- Non-streaming with polling: not supported by qwen3-omni-flash
- Audio output (`modalities=["text", "audio"]`): adds complexity
  (base64 audio decoding, playback). Text-only output is sufficient
  for this demo.

## R5: Python Tooling for Code Quality

**Decision**: Use Ruff for linting and formatting, mypy for type
checking, as Python equivalents of the constitution's ESLint/Prettier/
TypeScript requirements.

**Rationale**: The constitution mandates linting, formatting, and
strict typing. Python equivalents are well-established:

| Constitution Requirement | Python Equivalent |
|--------------------------|-------------------|
| ESLint | Ruff (linter) |
| Prettier | Ruff format (formatter) |
| TypeScript strict mode | mypy --strict (type checker) |
| JSDoc/TSDoc | Google-style docstrings |
| 50-line function limit | Enforced via code review |

**Configuration**: All tooling configured in `pyproject.toml`.

**Alternatives considered**:
- Flake8 + Black + isort: three separate tools vs. Ruff which combines
  all three. Ruff is faster and simpler.
- Pylint: slower, more opinionated. Ruff covers the needed rules.
