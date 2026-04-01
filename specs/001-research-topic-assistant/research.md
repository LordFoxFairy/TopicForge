# Research Topic Assistant MVP Research

## Recommended Approach

Use a single-process Python web app with:

- `FastAPI` for the HTTP interface
- `LangChain 1.x` `create_agent` as the agent entry point
- `langchain-openai` for the OpenAI model binding
- one lightweight web-search tool exposed to the agent
- in-memory session history keyed by browser session id

This is the best fit because it keeps the demo small, preserves architectural boundaries, and still demonstrates real agent looping with tool calls.

## Approaches Considered

### 1. FastAPI + LangChain Agent + Minimal HTML/JS

**Pros**

- Cleanest fit for a lightweight DDD split
- Easy to test at the HTTP boundary
- Keeps UI minimal while still being a real web app
- Easy to inject fake advisors during tests

**Cons**

- Requires a small amount of HTML, CSS, and browser-side JavaScript

**Decision**

Chosen.

### 2. Streamlit + LangChain Agent

**Pros**

- Fastest raw path to a demo UI
- Very little frontend code

**Cons**

- Architecture becomes framework-shaped rather than domain-shaped
- Testing and dependency injection are less clean
- Harder to present as an elegant minimal DDD example

**Decision**

Rejected because the user explicitly asked for lightweight DDD and design-pattern thinking, not just the fastest toy UI.

### 3. Split frontend/backend app

**Pros**

- More scalable long term
- Cleaner separation for a larger product

**Cons**

- Immediate overkill for an MVP demo
- Adds build tooling, duplicate validation paths, and more files than the value justifies

**Decision**

Rejected as unnecessary for the requested MVP scope.

## External Integrations

### OpenAI model

- Use `ChatOpenAI`
- Default model: `gpt-4.1-mini`
- Make model overridable through `OPENAI_MODEL`

Reasoning: the model is good enough for synthesis and tool usage while remaining practical for local demo work.

### Online search

- Use a lightweight search client as a single agent tool
- Return title, URL, and snippet only
- Bound the number of results to keep prompts compact

Reasoning: the user wants real external search, but the MVP does not need a full retrieval pipeline.

## Architecture Style

Use a lightweight ports-and-adapters shape:

- **Domain**: immutable recommendation objects and session concepts
- **Application**: use-case service that coordinates session history and the advisor port
- **Infrastructure**: LangChain/OpenAI agent plus the concrete search tool
- **Interface**: FastAPI routes and one minimal page

This gives the user a DDD-style structure without introducing repositories, ORMs, or other abstractions that the MVP does not need.

## Agent Behavior

The agent prompt should enforce this sequence:

1. Understand the user's current research brief.
2. Use search when evidence is needed or confidence is low.
3. Compare 2-3 plausible directions.
4. Return a structured recommendation with explicit evidence.

This keeps the "loop" inside the agent runtime while the browser session provides the outer conversational loop.
