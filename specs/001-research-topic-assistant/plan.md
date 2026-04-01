# Research Topic Assistant MVP Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a minimal web demo that accepts a research brief and returns a source-backed recommendation using a LangChain 1.x `create_agent` workflow.

**Architecture:** Use a lightweight ports-and-adapters design. FastAPI serves the UI and API, an application service manages session history, domain models define the structured response, and infrastructure provides a LangChain/OpenAI advisor plus a web-search tool.

**Tech Stack:** Python 3.13, FastAPI, LangChain 1.x, langchain-openai, lightweight search client, pytest, ruff

---

## Summary

Implement a one-page research-topic assistant that turns a user brief into a structured recommendation. The MVP must support multi-turn refinement in a single session, keep architecture minimal but intentional, and stay demo-friendly.

## Technical Context

**Language/Version**: Python 3.13  
**Primary Dependencies**: FastAPI, Jinja2, LangChain 1.x, langchain-openai, duckduckgo-search or equivalent lightweight search client  
**Storage**: In-memory session state only  
**Testing**: pytest  
**Target Platform**: Local developer machine, browser-based demo  
**Project Type**: Web app  
**Performance Goals**: Demo response in a single request cycle; keep prompts bounded and tool results concise  
**Constraints**: Must use `create_agent`; must use OpenAI API and online search; avoid unnecessary persistence or frontend framework complexity  
**Scale/Scope**: Single-process MVP for one local operator or a few local demo sessions

## Constitution Check

- [x] Current feature has a spec at `specs/001-research-topic-assistant/spec.md`
- [x] Unresolved clarifications are either answered or explicitly bounded
- [x] A failing automated test is identified for each behavior-changing slice
- [x] Planned work fits the repository's `src/` + `tests/` structure
- [x] The implementation can be verified with the repo's standard `make` gates

## Project Structure

### Documentation (this feature)

```text
specs/001-research-topic-assistant/
├── contracts/
│   └── http-api.md
├── data-model.md
├── plan.md
├── quickstart.md
├── research.md
└── spec.md
```

### Source Code (repository root)

```text
src/demo/
├── research/
│   ├── application/
│   ├── domain/
│   └── infrastructure/
└── web/
    ├── static/
    └── templates/

tests/
├── contract/
├── integration/
└── unit/
```

**Structure Decision**: Keep one package and one web app entrypoint. DDD boundaries are expressed as focused modules, not as multiple deployable services.

## Task Plan

## Chunk 1: Foundation and Dependencies

### Task 1: Add runtime dependencies and config

**Files:**
- Modify: `pyproject.toml`
- Modify: `README.md`

- [ ] **Step 1: Add the failing dependency expectations in tests if needed**
- [ ] **Step 2: Add FastAPI, Jinja2, LangChain, langchain-openai, and the search client**
- [ ] **Step 3: Update README quickstart for the web app**
- [ ] **Step 4: Sync the environment and confirm imports resolve**

## Chunk 2: Application Slice

### Task 2: Define the domain and application contracts

**Files:**
- Create: `src/demo/research/domain/models.py`
- Create: `src/demo/research/application/ports.py`
- Create: `src/demo/research/application/service.py`
- Test: `tests/integration/test_research_service.py`

- [ ] **Step 1: Write the failing integration test for a fake advisor and session continuity**
- [ ] **Step 2: Run the test and verify it fails for the missing service**
- [ ] **Step 3: Implement the minimal domain models and application service**
- [ ] **Step 4: Run the integration test and verify it passes**

## Chunk 3: HTTP Interface

### Task 3: Build the minimal web interface and API

**Files:**
- Create: `src/demo/web/app.py`
- Create: `src/demo/web/templates/index.html`
- Create: `src/demo/web/static/app.css`
- Test: `tests/contract/test_chat_api.py`

- [ ] **Step 1: Write the failing contract tests for `GET /` and `POST /api/chat`**
- [ ] **Step 2: Run the tests and verify they fail**
- [ ] **Step 3: Implement the FastAPI app with dependency injection and in-memory sessions**
- [ ] **Step 4: Re-run the contract tests and verify they pass**

## Chunk 4: Infrastructure Advisor

### Task 4: Add the LangChain advisor and search tool

**Files:**
- Create: `src/demo/research/infrastructure/config.py`
- Create: `src/demo/research/infrastructure/search.py`
- Create: `src/demo/research/infrastructure/advisor.py`
- Test: `tests/unit/test_config.py`

- [ ] **Step 1: Write the failing config test for missing API key handling**
- [ ] **Step 2: Run the test and verify it fails**
- [ ] **Step 3: Implement the OpenAI/LangChain advisor factory using `create_agent` and the search tool**
- [ ] **Step 4: Run focused tests and verify the config behavior passes**

## Chunk 5: Final Wiring and Verification

### Task 5: Wire production dependencies and finish the MVP

**Files:**
- Modify: `src/demo/web/app.py`
- Modify: `src/demo/__main__.py`
- Test: `tests/unit/test_smoke.py`

- [ ] **Step 1: Add the failing smoke test for the app entrypoint**
- [ ] **Step 2: Run the smoke test and verify it fails if needed**
- [ ] **Step 3: Wire the real advisor into the app dependency graph**
- [ ] **Step 4: Run `make check` and a focused app smoke test**

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
