# Implementation Plan: Qwen Multimodal Chat

**Branch**: `001-qwen-multimodal-chat` | **Date**: 2026-02-28 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-qwen-multimodal-chat/spec.md`

## Summary

Build a multimodal AI chat web application using Python and Streamlit
that enables users to upload images, audio, or video alongside a text
prompt. The application calls the Qwen qwen3-omni-flash model via the
DashScope OpenAI-compatible API (streaming required) and displays the
AI's text response in a conversational chat interface. The homepage
presents a centered input area that transitions to a bottom-fixed
layout after the first message exchange.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: Streamlit >= 1.45, OpenAI Python SDK >= 1.52.0
**Storage**: N/A (session-only state via `st.session_state`)
**Testing**: pytest, pytest-cov, pytest-mock
**Target Platform**: Web browser (Streamlit server, localhost or deployed)
**Project Type**: web-app (single-process Streamlit application)
**Performance Goals**: Page interactive within 3s (Streamlit cold start), API timeout at 30s
**Constraints**: Streaming mandatory for qwen3-omni-flash, single modality per message, max 500MB video / 10MB image / 20MB audio
**Scale/Scope**: Single-user demo application, 1 main page, ~15 source files

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| # | Principle | Status | Notes |
|---|-----------|--------|-------|
| I | Code Quality | PASS (adapted) | Ruff replaces ESLint; Black replaces Prettier; mypy replaces TypeScript strict; Google-style docstrings replace JSDoc. See Complexity Tracking. |
| II | Testing Standards | PASS | pytest for unit/integration tests; 80% coverage target for `src/` modules; mocked API calls; `tests/` mirrors `src/` structure. |
| III | UX Consistency | PASS (partial) | Unified upload + chat pattern for all 3 media types. Clipboard paste limited to Streamlit's native support. Custom CSS for layout transition. |
| IV | Performance | PASS (adapted) | 2s LCP not applicable to server-rendered Streamlit (cold start ~3s typical). Bundle size constraint N/A. 30s API timeout enforced. Memory cleanup via session state management. |

## Project Structure

### Documentation (this feature)

```text
specs/001-qwen-multimodal-chat/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
app.py
src/
├── __init__.py
├── config.py
├── api/
│   ├── __init__.py
│   └── qwen_client.py
├── components/
│   ├── __init__.py
│   ├── chat_ui.py
│   ├── media_upload.py
│   └── styles.py
├── models/
│   ├── __init__.py
│   ├── conversation.py
│   └── media.py
└── utils/
    ├── __init__.py
    ├── validators.py
    └── media.py
tests/
├── __init__.py
├── conftest.py
├── unit/
│   ├── __init__.py
│   ├── test_validators.py
│   ├── test_qwen_client.py
│   ├── test_media_utils.py
│   └── test_models.py
└── integration/
    ├── __init__.py
    └── test_chat_flow.py
.env
requirements.txt
pyproject.toml
```

**Structure Decision**: Single-project Python layout. Streamlit serves
as both frontend and backend in a single process. No separate
frontend/backend split is needed since Streamlit handles rendering
server-side and the DashScope API is called directly from Python
(no browser-side API key exposure risk).

## Complexity Tracking

> Constitution was authored for TypeScript/React/Vite. The user has
> directed implementation in Python/Streamlit. The following table
> documents adaptations.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Python + Streamlit instead of Vite + TypeScript | User explicitly requested Python + Streamlit | N/A -- user directive overrides constitution technology constraint |
| Ruff/Black instead of ESLint/Prettier | Python equivalents for the same code quality gates | JS tooling cannot apply to Python |
| mypy instead of TypeScript strict mode | Python type checking equivalent | TypeScript is not available in Python ecosystem |
| No React.memo / useMemo / useCallback | Streamlit is server-rendered; no client-side React component lifecycle | These React APIs do not exist in Streamlit |
| LCP > 2s allowed (Streamlit cold start ~3s) | Streamlit's architecture includes server-side rendering overhead on first load | Streamlit is the chosen framework; cold start is inherent |
| No JS bundle size constraint | Streamlit bundles its own JS; not controllable by app developer | Framework limitation, not app design choice |
| Clipboard paste partially supported | Streamlit's native `st.chat_input(accept_file=True)` supports drag-and-drop and click, but clipboard paste depends on browser/Streamlit version | Acceptable trade-off for development simplicity |
