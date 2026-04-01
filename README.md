# Demo

Personal-first Codex workspace configured for Spec-Driven Development first and
Test-Driven Development immediately after.

## What This Repo Optimizes For

- Specs, plans, and tasks live next to the code instead of inside chat history.
- Codex has stable repo-level guidance through `AGENTS.md`, `.codex/`, and
  `.specify/`.
- Day-to-day development stays fast through a small set of `make` commands.

## Default Workflow

1. Create the next numbered feature:

   ```sh
   make feature DESC="Add a useful capability"
   ```

2. In Codex, run the spec workflow:

   - `$speckit-specify`
   - `$speckit-clarify` when needed
   - `$speckit-plan`
   - `$speckit-tasks`
   - `$speckit-implement`

3. Implement each user story with failing tests first.
4. Finish by running:

   ```sh
   make check
   ```

## Project Layout

```text
.agents/          # Shared Spec Kit skills for Codex
.codex/           # Project-level Codex runtime config
.specify/         # Spec Kit templates, scripts, constitution
specs/            # Feature specs, plans, tasks, research
src/              # Application code
tests/            # Unit, integration, and contract tests
tasks/            # Local-only scratchpad, ignored by git
```

## Commands

```sh
make bootstrap
make feature DESC="Add a useful capability"
make plan
make lint
make format
make test
make test-one TEST=tests/unit/test_smoke.py
make check
```

## Research Topic Assistant MVP

Set the OpenAI API key, then run the app locally:

```sh
export OPENAI_API_KEY=your_key
export OPENAI_MODEL=gpt-4.1-mini
uv run uvicorn demo.web.app:app --reload
```

Open `http://127.0.0.1:8000`.

DeepSeek can be used through the same OpenAI-compatible variables:

```sh
export OPENAI_API_KEY=your_deepseek_key
export OPENAI_BASE_URL=https://api.deepseek.com
export OPENAI_MODEL=deepseek-chat
uv run uvicorn demo.web.app:app --reload
```

For a deterministic browser smoke test without calling OpenAI, run:

```sh
DEMO_USE_MOCK_ADVISOR=1 uv run uvicorn demo.web.app:app --reload
npm run test:e2e
```

## Notes

- `tasks/` is intentionally local-only.
- `docs/` is currently ignored and reserved for non-workflow assets.
- `.agents/skills/` and `.specify/` are part of the shared workflow; do not
  casually edit them during normal feature work.
