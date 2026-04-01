# Tasks: Research Topic Assistant MVP

**Input**: Design documents from `/specs/001-research-topic-assistant/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/http-api.md`

**Tests**: Tests are REQUIRED for every behavior change. Each slice starts with explicit failing-test tasks before implementation.

## Phase 1: Setup

- [ ] T001 Update `pyproject.toml` with the FastAPI/LangChain runtime dependencies.
- [ ] T002 Update `README.md` with run instructions for the web demo.

## Phase 2: Foundation

- [ ] T003 Create `src/demo/research/domain/models.py` for the recommendation structures.
- [ ] T004 Create `src/demo/research/application/ports.py` for the advisor contract.
- [ ] T005 Create `src/demo/research/application/service.py` for session-aware orchestration.

## Phase 3: User Story 1 - Generate a research recommendation (Priority: P1) 🎯 MVP

**Independent Test**: Submit one prompt and receive structured recommendation JSON plus the rendered page shell.

### Tests for User Story 1

- [ ] T006 [US1] Write `tests/integration/test_research_service.py` with a fake advisor and verify the first request produces a recommendation.
- [ ] T007 [US1] Write `tests/contract/test_chat_api.py` covering `GET /` and `POST /api/chat`.

### Implementation for User Story 1

- [ ] T008 [US1] Create `src/demo/web/app.py` with dependency injection and API routes.
- [ ] T009 [US1] Create `src/demo/web/templates/index.html` with a minimal form and result panel.
- [ ] T010 [US1] Create `src/demo/web/static/app.css` for lightweight styling.

## Phase 4: User Story 2 - Continue refining the same topic (Priority: P2)

**Independent Test**: Submit a second message with the same `session_id` and verify the application passes prior context to the advisor.

### Tests for User Story 2

- [ ] T011 [US2] Extend `tests/integration/test_research_service.py` to verify follow-up history is preserved.

### Implementation for User Story 2

- [ ] T012 [US2] Extend `src/demo/research/application/service.py` to store and replay session history.
- [ ] T013 [US2] Extend `src/demo/web/templates/index.html` client logic to retain `session_id` between requests.

## Phase 5: User Story 3 - Handle operational failures clearly (Priority: P3)

**Independent Test**: Missing configuration raises a bounded error and the API surfaces it cleanly.

### Tests for User Story 3

- [ ] T014 [US3] Write `tests/unit/test_config.py` for missing API key handling.

### Implementation for User Story 3

- [ ] T015 [US3] Create `src/demo/research/infrastructure/config.py` for runtime settings.
- [ ] T016 [US3] Create `src/demo/research/infrastructure/search.py` for the search tool.
- [ ] T017 [US3] Create `src/demo/research/infrastructure/advisor.py` using `create_agent`.

## Phase 6: Polish & Verification

- [ ] T018 Update `src/demo/__main__.py` to explain how to run the web app.
- [ ] T019 Run `make check`.
- [ ] T020 Run a focused `pytest` target for the web contract tests.
