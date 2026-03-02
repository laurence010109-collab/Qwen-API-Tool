<!--
  === Sync Impact Report ===
  Version change: N/A (initial) → 1.0.0
  Modified principles: N/A (initial creation)
  Added sections:
    - Core Principles (4 principles: Code Quality, Testing Standards,
      User Experience Consistency, Performance Requirements)
    - Technology Constraints
    - Development Workflow
    - Governance
  Removed sections: N/A
  Templates requiring updates:
    - .specify/templates/plan-template.md ✅ no update needed
      (Constitution Check section dynamically references this file)
    - .specify/templates/spec-template.md ✅ no update needed
      (User Scenarios, Requirements, Success Criteria align with principles)
    - .specify/templates/tasks-template.md ✅ no update needed
      (Phase structure and testing guidance compatible)
    - .specify/templates/checklist-template.md ✅ no update needed
    - .specify/templates/agent-file-template.md ✅ no update needed
  Follow-up TODOs: None
-->

# Qwen Multimodal Demo Constitution

## Core Principles

### I. Code Quality

- All source code MUST pass linting and formatting checks before merge.
  Automated linting (ESLint or equivalent) and formatting (Prettier or
  equivalent) MUST be configured and enforced in CI.
- Functions and modules MUST have a single, clear responsibility.
  No function SHALL exceed 50 lines of logic without explicit
  justification documented in a complexity tracking table.
- TypeScript strict mode MUST be enabled. Use of `any` is prohibited
  unless accompanied by an inline rationale comment and tracked as
  technical debt.
- Dead code, unused imports, and commented-out code blocks MUST be
  removed before merge. No TODO comments are permitted in production
  code without a linked issue or tracking ID.
- All public APIs (exported functions, components, hooks) MUST include
  JSDoc or TSDoc documentation covering parameters, return values,
  and thrown errors.

### II. Testing Standards

- Every user-facing feature MUST have at least one integration test
  that validates the end-to-end user journey before the feature is
  considered complete.
- Unit tests MUST cover all utility functions, service modules, and
  data transformation logic. Minimum coverage threshold: 80% line
  coverage for service and utility modules.
- Tests MUST be deterministic and isolated. No test SHALL depend on
  network calls, external APIs, or shared mutable state. External
  dependencies MUST be mocked or stubbed.
- Test files MUST be co-located with or mirror the directory structure
  of the source code they test (e.g., `src/services/api.ts` tested by
  `tests/services/api.test.ts` or `src/services/__tests__/api.test.ts`).
- Regression tests MUST be added for every confirmed bug fix. The test
  MUST reproduce the original failure before the fix is applied.

### III. User Experience Consistency

- The application MUST present a unified visual language: consistent
  spacing, typography, color palette, and component styling across all
  views and interaction modes (image, audio, video).
- All interactive elements MUST provide immediate visual feedback
  (loading states, hover effects, disabled states). No user action
  SHALL appear to produce zero response for more than 200ms.
- Error states MUST be communicated to the user with clear, actionable
  messages in the user's language. Raw API errors or stack traces MUST
  NOT be displayed in the UI.
- The multimodal input workflow (upload, preview, submit) MUST follow
  the same interaction pattern regardless of media type. Users MUST
  NOT need to learn separate workflows for image, audio, and video.
- Accessibility requirements: all interactive elements MUST be keyboard
  navigable, media previews MUST include appropriate ARIA labels, and
  color contrast MUST meet WCAG 2.1 AA standards.

### IV. Performance Requirements

- Initial page load (Largest Contentful Paint) MUST complete within
  2 seconds on a 4G connection. Total JavaScript bundle size MUST NOT
  exceed 300KB gzipped without explicit justification.
- API response handling MUST include timeout limits (maximum 30 seconds
  for model inference calls). The UI MUST display a loading indicator
  within 100ms of request initiation.
- Media file uploads MUST be validated on the client side before
  transmission. File size limits (50MB for video, 10MB for images,
  20MB for audio) MUST be enforced with clear user feedback on
  violation.
- No component re-render SHALL be triggered without a meaningful state
  change. React.memo, useMemo, and useCallback MUST be applied where
  profiling demonstrates unnecessary re-renders exceeding 5ms.
- Memory leaks from media previews (object URLs, audio/video elements)
  MUST be prevented by revoking URLs and releasing resources on
  component unmount.

## Technology Constraints

- **Runtime**: Vite + TypeScript (strict mode) for the frontend.
- **API Integration**: All upstream API calls (Qwen model) MUST route
  through the local dev server proxy (`/api/qwen-omni`). API keys
  MUST NOT be exposed to the browser environment.
- **Supported media formats**:
  - Image: `.png`, `.jpg`, `.jpeg`, `.webp`
  - Audio: `.mp3`, `.wav`, `.m4a`
  - Video: `.mp4`, `.mov`
- **Pure text input is not supported.** Every submission MUST include
  at least one media attachment alongside the text prompt.
- **Environment configuration**: Secrets MUST reside in server-only
  environment variables (no `VITE_` prefix). Only non-sensitive
  config flags may use the `VITE_` prefix.

## Development Workflow

- **Branch strategy**: Feature branches MUST be created from the main
  branch and named descriptively (e.g., `feat/video-upload`,
  `fix/audio-preview-crash`).
- **Code review**: All changes MUST be reviewed by at least one other
  contributor before merge. The reviewer MUST verify compliance with
  all four core principles.
- **Pre-merge gates**: Linting, type checking, and all tests MUST pass.
  No merge is permitted with failing checks.
- **Commit messages**: MUST follow Conventional Commits format
  (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `perf:`, `chore:`).
- **Dependency management**: New dependencies MUST be justified.
  Packages with fewer than 100 weekly downloads or no maintenance
  activity in 12 months MUST NOT be introduced without documented
  rationale.

## Governance

- This constitution supersedes all other development practices and
  guidelines for this project. In case of conflict, the constitution
  prevails.
- **Amendment procedure**: Any team member MAY propose an amendment.
  Amendments MUST be documented as a pull request modifying this file,
  reviewed and approved by at least one other contributor, and MUST
  include a version bump following semantic versioning:
  - MAJOR: Principle removal, redefinition, or backward-incompatible
    governance change.
  - MINOR: New principle or section added, or materially expanded
    guidance.
  - PATCH: Clarifications, wording improvements, typo fixes.
- **Compliance review**: At each feature milestone, the team MUST
  verify that the implementation adheres to all four core principles.
  Non-compliance MUST be resolved before the milestone is closed.
- **Runtime guidance**: Refer to `.specify/templates/agent-file-template.md`
  for development guidance that supplements this constitution.

**Version**: 1.0.0 | **Ratified**: 2026-02-28 | **Last Amended**: 2026-02-28
