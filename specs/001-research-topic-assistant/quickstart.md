# Quickstart

## Environment

Set at least:

```bash
export OPENAI_API_KEY=your_key
export OPENAI_MODEL=gpt-4.1-mini
```

## Install

```bash
make bootstrap
```

## Run

```bash
uv run uvicorn demo.web.app:app --reload
```

Open `http://127.0.0.1:8000`.

## Verify

```bash
make check
```

Optional focused API smoke test:

```bash
uv run pytest tests/contract/test_chat_api.py -v
```
