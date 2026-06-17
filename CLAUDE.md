# CLAUDE.md — Job Search Agent

## What this project does
Scrapes job listings daily using JobSpy, scores them against my target criteria, and generates tailored resume summaries and cover letters using the Anthropic API. I review and send all applications manually — nothing auto-submits.

## Architecture rules

- **Scrapers are stateless.** They take search params, return `list[JobListing]`, raise on failure. No DB access, no side effects.
- **Scorer is pure functions.** `score_listing(listing, profile) -> int` — no I/O, no randomness, fully testable.
- **All LLM calls go through `agent/llm_client.py`.** Never import the Anthropic SDK anywhere else.
- **SQLite is the only persistence layer.** No files used as state. All job tracking goes in the DB.
- **Config is loaded once at startup** via `config/loader.py` and passed down — never re-read mid-run.

## Coding conventions

- Python 3.11+ with type hints on every function signature
- Pydantic v2 for all data models (use `model_validator`, not `validator`)
- `loguru` for all logging — `from loguru import logger` — never use `print()`
- Raise specific exceptions (e.g. `ScraperError`, `LLMError`) — never bare `except:`
- All scraper methods must handle rate limiting with exponential backoff (use `tenacity`)
- Format with `black`, lint with `ruff`

## Key files

| File | Purpose |
|------|---------|
| `config/profile.yaml` | My resume data and job criteria — gitignored, never commit |
| `config/profile.example.yaml` | Template — always keep in sync with profile.yaml schema |
| `agent/models.py` | All Pydantic models — `JobListing`, `ApplicationRecord`, `ScoredListing` |
| `agent/scorer.py` | Scoring logic — tweak weights here, keep as pure functions |
| `agent/llm_client.py` | All Anthropic API calls — single source of truth |
| `db/database.py` | SQLAlchemy setup, session management, upsert logic |

## Testing rules

- Run with: `pytest tests/ -v`
- Every scraper function needs a test using fixture data in `tests/fixtures/`
- **Never make real HTTP calls in tests** — mock with `httpx` or load fixture JSON
- **Never call the Anthropic API in tests** — mock `llm_client.py`
- Scorer tests must cover edge cases: missing fields, zero scores, max scores

## CLI commands

```bash
python main.py run           # Full pipeline: scrape → score → draft → digest
python main.py search        # Scrape and score only, no LLM drafts
python main.py status        # Show application pipeline from DB
python main.py mark-applied  # Mark a role applied (prompts for job_id)
```

## Environment variables