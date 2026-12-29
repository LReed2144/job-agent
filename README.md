# job-agent

An AI job search pipeline. It scrapes fresh listings, scores each one against your profile, and drafts a tailored resume summary and cover letter for the roles worth applying to. You review everything in a Streamlit dashboard before anything goes out.

## How it works

```
scrape (JobSpy)  ->  score (pure functions)  ->  draft (Claude API)  ->  review and track (Streamlit + SQLite)
```

| Stage | Where | What happens |
|---|---|---|
| Scrape | `scrapers/` | Pulls listings with JobSpy. Stateless, with retries and exponential backoff. |
| Score | `agent/scorer.py` | Scores each listing on weighted matches for title, keywords, industry, seniority and company. Pure functions with no I/O, so every edge case is unit-tested. |
| Draft | `agent/llm_client.py`, `templates/` | Listings above your `min_score` get a resume summary and cover letter written by Claude from Jinja2 templates. Every LLM call goes through one client module. |
| Track | `db/`, `app.py` | SQLite stores listings and application status. The dashboard lets you pass on roles, add notes, add jobs by hand, generate drafts and follow-up messages, and mark applications sent. |

## Quick start

```bash
git clone https://github.com/LReed2144/job-agent.git
cd job-agent
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt streamlit python-jobspy

# Your resume data and job criteria. profile.yaml is gitignored.
cp config/profile.example.yaml config/profile.yaml

export ANTHROPIC_API_KEY=your-key
streamlit run app.py
```

## CLI

```bash
python main.py run           # Full pipeline: scrape -> score -> draft -> digest
python main.py search        # Scrape and score only, no LLM drafts
python main.py status        # Show the application pipeline from the DB
python main.py mark-applied  # Mark a role as applied
```

`run` takes `--profile` to point at a different profile file and `--min-score` to override the draft threshold.

## Your profile

`config/profile.yaml` drives everything: target titles, required, preferred and excluded keywords, industries, seniority levels, location, scoring weights, and the minimum score a listing needs before the agent spends tokens drafting for it. Start from `config/profile.example.yaml`.

## Design choices

- **Scoring is deterministic.** The LLM writes; it does not decide what is a good match. Scores come from plain functions you can read, test and tune.
- **One door to the model.** The Anthropic SDK is imported in exactly one module, which keeps prompts, model choice and error handling in one place.
- **Typed all the way through.** Pydantic v2 models for listings, scored listings and application records.
- **Tests never touch the network.** Scrapers run against fixture JSON and the LLM client is mocked.

```bash
pytest tests/ -v
```

## Stack

Python 3.11+, Anthropic API, JobSpy, Streamlit, SQLAlchemy + SQLite, Pydantic v2, Jinja2, Click, tenacity, loguru, pytest.
