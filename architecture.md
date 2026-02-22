# Architecture & Specifications

## Tech Stack
- **Language:** Python 3.11+
- **Agent/LLM:** Groq API (for filtering/ranking job roles)
- **Scraping:** python-jobspy (Indeed, LinkedIn, Naukri) & Playwright (for dynamic sites)
- **Data Validation:** Pydantic v2
- **Environment Management:** `uv`

## Directory Structure
The agent must strictly follow this layout:
```text
/
├── instructions.md
├── architecture.md
├── tasks/
│   ├── todo.md
│   └── lessons.md
├── src/
│   ├── main.py              # Entry point
│   ├── scrapers/            # Platform-specific scraping logic
│   ├── agents/              # Filtering and ranking logic using LLMs
│   ├── models/              # Pydantic schemas for Job profiles
│   └── utils/               # File deduplication and export logic (CSV/JSON)
├── data/                    # Local storage for seen_jobs.json (gitignored)
└── requirements.txt         # or pyproject.toml