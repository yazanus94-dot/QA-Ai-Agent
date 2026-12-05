# QA AI Agent — Local-LLM Test Assistant

[![CI](https://github.com/yazanus94-dot/QA-Ai-Agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/yazanus94-dot/QA-Ai-Agent/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)

> **Attribution.** This repository is an imported, MIT-licensed project by
> **Megha R Patange**, originally published at
> [`kalpmegha5-dev/qa-ai-agent`](https://github.com/kalpmegha5-dev/qa-ai-agent).
> Yazan Aljabari (`yazanus94-dot`) extracted and professionalized it for
> portfolio presentation. Original authorship and the MIT copyright notice are
> retained; see [UPSTREAM.md](UPSTREAM.md).

A Streamlit application that uses a **local Ollama model** to help QA engineers
analyse requirements, identify gaps and risks, consolidate BA/PO clarification
questions, and generate structured test scenarios and test cases.

**Status:** working prototype. AI output requires QA review and is not a
substitute for confirmed business rules.

## What it does

1. **Requirement analysis** — summary, gaps, ambiguities, conflicts, external
   dependencies, risks, assumptions, and readiness.
2. **QA scenario generation** — positive, negative, boundary, and edge cases.
3. **Clarification loop** — consolidated BA/PO questions, response review, and
   in-session clarification history.
4. **Test-case generation** — up to 17 structured cases in two batched calls
   (Positive/Negative/Boundary, then Edge Case/Regression), with IDs,
   preconditions, steps, expected results, and priorities.

## Architecture

```text
QA engineer
   ↓
Streamlit UI (app.py)
   ↓
requirement_analyzer.py  +  agent.py
   ↓
Local Ollama HTTP API (/api/generate)
   ↓
JSON → validated/normalised Python data → tables, CSV export
```

| File | Role |
|---|---|
| `app.py` | Streamlit UI, tables, CSV export, clarification history |
| `requirement_analyzer.py` | Requirement analysis and clarification review |
| `agent.py` | Batched test-case generation and normalisation |
| `.streamlit/config.toml` | Theme only; no secrets |
| `tests/` | Deterministic unit tests for pure helpers |

No cloud AI API is used. Requirement text is sent to the local Ollama service.

## Supported models

Any model available in your local Ollama installation can be selected with
`OLLAMA_MODEL`. The documented default is `qwen2.5:3b` (the original project's
choice). The exact output quality depends on the model; smaller models may
return incomplete JSON on long prompts.

## Configuration

Copy `.env.example` to `.env` (never commit `.env`):

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Ollama generate endpoint |
| `OLLAMA_MODEL` | `qwen2.5:3b` | Ollama model name |
| `OLLAMA_TIMEOUT` | `600` | Request timeout in seconds |
| `OLLAMA_CONTEXT_SIZE` | `8192` in `agent.py`, `4096` in `requirement_analyzer.py` | Model context window |
| `OLLAMA_ANALYSIS_TOKENS` | `2200` | Max tokens for requirement analysis |
| `OLLAMA_CLARIFICATION_TOKENS` | `2200` | Max tokens for clarification review |

No API keys, tokens, or passwords are required or stored.

## Run locally

Prerequisites: Python 3.11+, Git, and
[Ollama](https://ollama.com/) running locally.

```bash
git clone https://github.com/yazanus94-dot/QA-Ai-Agent.git
cd QA-Ai-Agent

python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate

pip install -r requirements-dev.txt
pip install -e .

ollama pull qwen2.5:3b     # or another model you prefer
python -m streamlit run app.py
```

To use an installed model without editing code:

```powershell
$env:OLLAMA_MODEL = "llama3:latest"
python -m streamlit run app.py
```

## Tests and CI

```bash
pytest -q
ruff check .
```

The tests are deterministic and do not call Ollama or the network. They cover
the pure normalisation helpers plus mocked failures: timeouts, HTTP errors,
empty responses, malformed JSON, truncated output, missing `test_cases`, and
oversized inputs. Unknown, empty, or malformed categories are mapped to
**Uncategorized** — never silently to Positive. GitHub Actions runs lint,
tests, a compile check, and a Streamlit startup health check on Python 3.11
and 3.12.

Verified on this branch (Python 3.12, Windows, Chrome-independent):

```text
pytest: 54 passed
ruff:   All checks passed
python -m compileall: passed
Streamlit headless startup: HTTP 200
```

A live Ollama generation check (`llama3:latest`, 17 cases) was performed during
the earlier upstream extraction; it is not re-run by CI, which never requires a
live Ollama server.

## Limitations

- AI output is draft material; a QA professional must review it against
  confirmed business rules.
- Small local models can return malformed/incomplete JSON; the app reports an
  error rather than silently inventing cases.
- Inputs are capped (`MAX_REQUIREMENT_CHARS`, `MAX_CLARIFICATION_CHARS`) to
  reduce context/token failures; the app returns a clear validation error
  instead of truncating silently.
- HTTP errors are reported by status code only; response bodies are not echoed,
  so local server text is not exposed in the UI.
- No authentication, multi-user persistence, or production hardening.
- Only Ollama is supported; no OpenAI/Anthropic/cloud providers.
- Not validated for confidential or production-sensitive data.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Megha R Patange; original
attribution retained. Portfolio extraction/documentation by Yazan Aljabari.
