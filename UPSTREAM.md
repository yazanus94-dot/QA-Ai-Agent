# Upstream source and attribution

This repository contains an imported copy of an existing MIT-licensed project.
It is **not** original work by the repository owner.

| Item | Value |
|---|---|
| Original project | [`kalpmegha5-dev/qa-ai-agent`](https://github.com/kalpmegha5-dev/qa-ai-agent) |
| Original author | Megha R Patange |
| License | MIT (see [LICENSE](LICENSE); original copyright notice retained) |
| Imported artifact | `archive/qa-ai-agent-main.zip` |
| Portfolio adaptation | Yazan Aljabari (`yazanus94-dot`) |

## What was imported

The ZIP was inspected for unsafe paths and symlinks, then extracted into this
repository. The application code (`agent.py`, `app.py`,
`requirement_analyzer.py`), Streamlit theme, logo, original README, and LICENSE
come from the upstream project.

## What was changed here

- Added configuration through environment variables (`OLLAMA_URL`,
  `OLLAMA_MODEL`, timeouts, context/token limits) with a placeholder-only
  `.env.example`; no secret values are stored.
- Split runtime and development dependencies and added `pyproject.toml` with
  pytest/ruff configuration.
- Added deterministic unit tests for the pure normalisation/validation helpers.
- Added GitHub Actions CI for linting and tests.
- Rewrote the repository README to explain the actual architecture, configuration,
  execution, limitations, and attribution.
- Added this provenance document and an archive snapshot.

The original author's experience claim in the upstream README ("13+ years of QA
domain experience") belongs to the original author. It is not a claim about this
repository's maintainer and is not repeated as a portfolio claim here.
