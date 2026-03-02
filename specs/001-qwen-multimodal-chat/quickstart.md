# Quickstart: Qwen Multimodal Chat

## Prerequisites

- Python 3.11 or later
- A DashScope API key (from [Alibaba Cloud Model Studio](https://www.alibabacloud.com/help/en/model-studio/get-api-key))

## Setup

1. Clone the repository and switch to the feature branch:

```bash
git clone <repo-url>
cd test2
git checkout 001-qwen-multimodal-chat
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment variables:

```bash
cp .env.example .env
```

Edit `.env` and set your API key:

```
DASHSCOPE_API_KEY=sk-your-api-key-here
QWEN_API_ENDPOINT=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL=qwen3-omni-flash
```

## Run the Application

```bash
streamlit run app.py
```

The application opens at `http://localhost:8501`.

## Usage

1. The homepage displays a centered chat input area.
2. Click the attachment icon (or drag-and-drop a file) to attach
   an image, audio, or video file.
3. Type a text prompt (e.g., "Describe this image" or "Summarize
   this video").
4. Press Enter or click Send.
5. The AI response appears in the conversation thread above.
6. Continue the conversation by attaching new media files.

**Supported file types**:
- Image: `.png`, `.jpg`, `.jpeg`, `.webp` (max 10MB)
- Audio: `.mp3`, `.wav`, `.m4a` (max 20MB)
- Video: `.mp4`, `.mov` (max 500MB)

**Note**: Pure text messages (without a media attachment) are not
supported.

## Run Tests

```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

## Run Linting and Type Checking

```bash
ruff check src/ tests/
ruff format --check src/ tests/
mypy src/
```

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| "Invalid API key" error | Missing or wrong `DASHSCOPE_API_KEY` | Verify key in `.env` |
| Timeout on video upload | File too large or slow network | Reduce video size to < 500MB |
| "Unsupported file type" | Wrong file extension | Use supported formats listed above |
| Streamlit not found | Dependencies not installed | Run `pip install -r requirements.txt` |
