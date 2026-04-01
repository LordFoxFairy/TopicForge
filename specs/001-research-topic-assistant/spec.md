# Feature Specification: Research Topic Assistant MVP

**Feature Branch**: `001-research-topic-assistant`  
**Created**: 2026-04-01  
**Status**: Draft  
**Input**: User description: "Build a minimal web demo that helps a researcher explore a topic, compare directions, and receive a recommendation. Use LangChain 1.x+, `create_agent`, OpenAI API, and online search. Keep it lightweight, elegant, and suitable for SDD first and TDD immediately after."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate a research recommendation (Priority: P1)

The user opens a minimal web page, enters a research problem or rough idea, and receives a structured recommendation containing candidate directions, a comparison, a recommended path, and source-backed evidence.

**Why this priority**: This is the core value of the demo. If this story works alone, the MVP is already demonstrable.

**Independent Test**: Start the web app, submit a research prompt, and verify that the response contains at least one candidate direction, one recommendation, and one cited source.

**Acceptance Scenarios**:

1. **Given** the user provides a non-empty research brief, **When** they submit it, **Then** the system returns a structured response with topic framing, candidate directions, a recommendation, and evidence links.
2. **Given** the agent needs external context, **When** the request is processed, **Then** the system uses online search before producing the final recommendation.

---

### User Story 2 - Continue refining the same topic (Priority: P2)

The user can ask a follow-up question in the same browser session so the assistant keeps the ongoing context and refines the recommendation rather than starting over.

**Why this priority**: Multi-turn refinement is the simplest way to demonstrate the "non-stop loop" requirement without adding complex persistence.

**Independent Test**: Submit an initial prompt, then submit a follow-up in the same session and verify the second response still references the ongoing topic and uses the same session identifier.

**Acceptance Scenarios**:

1. **Given** an existing session with prior conversation, **When** the user asks for refinement, **Then** the follow-up request includes earlier context.
2. **Given** the follow-up narrows the scope, **When** the agent replies, **Then** the returned recommendation reflects the refined constraints rather than only the original broad topic.

---

### User Story 3 - Handle operational failures clearly (Priority: P3)

The user receives a lightweight, readable failure state when configuration or web search is unavailable, instead of a stack trace or empty page.

**Why this priority**: Demo-grade reliability matters, but this can be added after the core recommendation path.

**Independent Test**: Start the app without `OPENAI_API_KEY` or force search/tool failure and verify the UI shows a bounded error message.

**Acceptance Scenarios**:

1. **Given** the OpenAI API key is missing, **When** the user submits a request, **Then** the response explains the missing configuration in plain language.
2. **Given** the search tool fails during a request, **When** the agent cannot retrieve evidence, **Then** the UI shows a concise failure message and keeps the session usable for another attempt.

### Edge Cases

- The user provides a very vague prompt such as "AI for healthcare"; the system should still produce a bounded recommendation and state any assumptions.
- The search tool returns sparse or noisy results; the system should still return a recommendation but mark confidence conservatively.
- The user submits an empty prompt; the interface should reject it before calling the agent.
- The model or network call fails; the UI should show an actionable error banner rather than a traceback.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST expose a minimal web page that accepts a free-text research brief.
- **FR-002**: The system MUST process requests through a LangChain 1.x agent built with `create_agent`.
- **FR-003**: The system MUST use the OpenAI API as the LLM backend.
- **FR-004**: The system MUST provide the agent with an online search capability.
- **FR-005**: The system MUST return a structured recommendation with:
  - a brief framing of the user request,
  - 2-3 candidate directions,
  - a comparison of those directions,
  - one recommended direction,
  - next-step suggestions,
  - cited evidence.
- **FR-006**: The system MUST preserve conversation context for repeated requests within the same browser session.
- **FR-007**: The system MUST reject empty input before invoking the agent.
- **FR-008**: The system MUST show bounded user-facing error messages for missing configuration and upstream execution failures.
- **FR-009**: The system MUST keep implementation scope to a demo-grade single-process application with in-memory session state.
- **FR-010**: The system MUST remain simple enough to explain as a lightweight DDD architecture, with clear boundaries between interface, application, domain, and infrastructure code.

### Key Entities *(include if feature involves data)*

- **ResearchBrief**: The user's current free-text description of the research problem, background, and constraints.
- **ResearchSession**: The in-memory conversation context keyed by a session identifier.
- **CandidateDirection**: A potential research path containing title, rationale, feasibility, risks, and novelty angle.
- **EvidenceItem**: A cited source with title, URL, and supporting snippet.
- **ResearchRecommendation**: The structured result returned by the application service and rendered by the web interface.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A fresh user can submit a prompt from the web page and receive a full recommendation within one request/response cycle.
- **SC-002**: The returned recommendation includes at least 2 candidate directions and at least 2 cited evidence items when the external services are available.
- **SC-003**: A follow-up request in the same session reuses the prior context without requiring the user to re-enter the original brief.
- **SC-004**: The MVP can be started locally with one documented command sequence and verified by automated tests.

## Assumptions

- The user can provide a valid `OPENAI_API_KEY` in the local environment.
- Demo-grade web search can rely on a lightweight public search client instead of a paid retrieval stack.
- In-memory session state is acceptable because persistence and multi-user scale are out of scope for this MVP.
- The visual interface only needs one minimal page; authentication, databases, and background jobs are out of scope.
