# Job Radar - Autonomous Job Scraping Agent

Job Radar is an intelligent job scraping and filtering agent that automatically finds, evaluates, and ranks job postings from multiple platforms based on your candidate profile. It uses python-jobspy for scraping and Groq LLM for AI-powered job evaluation.

## Table of Contents

- [Project Overview](#project-overview)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Configuration Guide](#configuration-guide)
- [Usage](#usage)
- [Output Files](#output-files)
- [Troubleshooting](#troubleshooting)

---

## Project Overview

Job Radar automates the job search process by:

1. **Scraping** job postings from Indeed, LinkedIn, Naukri, ZipRecruiter, and Glassdoor
2. **Deduplicating** results to avoid processing the same job twice
3. **Evaluating** each job using Groq LLM against your candidate profile
4. **Exporting** ranked results to CSV and JSON formats

The agent is designed for freshers and entry-level candidates, with strict filtering to reject senior positions and jobs requiring extensive experience.

---

## Project Structure

```
job_radar/
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore rules
├── pyproject.toml            # Project dependencies and metadata
├── README.md                 # This file
├── architecture.md           # Technical architecture documentation
├── instructions.md           # Development instructions
├── data/                     # Data storage (gitignored)
│   └── seen_jobs.json        # Persistent storage of seen job URLs
├── output/                   # Export output files (gitignored)
│   ├── jobs_*.csv            # Ranked job listings
│   └── jobs_*.json           # Full job data in JSON format
├── src/                      # Source code
│   ├── __init__.py           # Package initialization
│   ├── main.py               # Entry point - orchestrates the pipeline
│   ├── agents/               # LLM-based filtering logic
│   │   ├── __init__.py       # Package exports
│   │   └── filter_agent.py   # JobEvaluator class using Groq API
│   ├── config/               # Configuration management
│   │   ├── __init__.py       # Config loader and Pydantic models
│   │   └── config.yaml       # User-editable configuration file
│   ├── models/               # Data models
│   │   ├── __init__.py       # Package exports
│   │   └── job.py            # JobPosting, JobFilterCriteria Pydantic models
│   ├── scrapers/             # Job scraping logic
│   │   ├── __init__.py       # Package exports
│   │   └── jobspy_wrapper.py # python-jobspy integration
│   └── utils/                # Utility functions
│       ├── __init__.py       # Package exports
│       ├── dedup.py          # JobTracker for URL deduplication
│       └── exporter.py       # ExportManager for CSV/JSON export
└── tasks/                    # Project management
    ├── todo.md               # Task tracker and phase reviews
    └── lessons.md            # Lessons learned
```

### File Descriptions

#### Root Configuration Files

| File | Description |
|------|-------------|
| `.env.example` | Template file for environment variables. Copy to `.env` and add your `GROQ_API_KEY` to enable LLM-based job filtering. Also contains optional proxy settings for scraping. |
| `.gitignore` | Git ignore rules for Python projects. Excludes `.env` (secrets), `__pycache__/`, `data/` (seen jobs), IDE files, and build artifacts to keep the repository clean. |
| `pyproject.toml` | Project configuration and dependency management. Defines Python 3.11+ requirement and 7 core dependencies including python-jobspy, groq, playwright, pydantic, pandas, python-dotenv, and pyyaml. |
| `architecture.md` | Technical architecture documentation outlining the tech stack (Python 3.11+, Groq API, python-jobspy, Pydantic v2) and the expected directory structure for the project. |
| `instructions.md` | Development workflow guidelines for the AI agent. Defines planning rules, subagent strategy, self-improvement loop, verification steps, and task management practices. |

#### Source Code - Main Entry

| File | Description |
|------|-------------|
| `src/__init__.py` | Package initialization file that defines the module structure and version (`0.1.0`). Documents the main components: config, models, scrapers, agents, and utils modules. |
| `src/main.py` | Main entry point that orchestrates the complete 3-phase pipeline: (1) load configuration and validate API key, (2) run scrapers to fetch jobs from multiple platforms with deduplication, (3) evaluate jobs using Groq LLM and export ranked results to CSV/JSON. Execute with `python -m src.main`. |

#### Source Code - Config Module

| File | Description |
|------|-------------|
| `src/config/__init__.py` | Configuration loader with Pydantic validation. Defines `SearchConfig` (roles, locations, experience), `FilteringConfig` (skills, exclude keywords), and `AppConfig` (complete config container). Loads from `config.yaml` and validates structure. |
| `src/config/config.yaml` | User-editable YAML configuration file. Contains job search parameters (5 AI/ML roles, 3 locations, 0-1 years experience), filtering criteria (required/preferred skills, exclude keywords like "Senior"), and platform list (Indeed, LinkedIn, Naukri, etc.). |

#### Source Code - Models Module

| File | Description |
|------|-------------|
| `src/models/__init__.py` | Package exports for data models. Exports `JobPosting`, `JobFilterCriteria`, and `ScrapedJobsResult` classes for use throughout the application. |
| `src/models/job.py` | Pydantic data models for the entire application. `JobPosting` stores job details (title, company, location, salary, URL, description) plus AI evaluation fields (confidence_score, match_reasons). `JobFilterCriteria` defines filtering rules. `ScrapedJobsResult` wraps scraped job lists with metadata. |

#### Source Code - Scrapers Module

| File | Description |
|------|-------------|
| `src/scrapers/__init__.py` | Package exports for scraping functionality. Exports the `run_scrapers()` function as the main entry point for job scraping operations. |
| `src/scrapers/jobspy_wrapper.py` | Wrapper around python-jobspy library to scrape jobs from Indeed, LinkedIn, Naukri, ZipRecruiter, and Glassdoor. Handles platform mapping, DataFrame-to-JobPosting conversion, salary extraction, and integrates with JobTracker for deduplication. Main function: `run_scrapers(config, results_per_role, tracker)`. |

#### Source Code - Agents Module

| File | Description |
|------|-------------|
| `src/agents/__init__.py` | Package exports for LLM-based filtering. Exports `JobEvaluator` class for AI-powered job evaluation using Groq API. |
| `src/agents/filter_agent.py` | LLM-based job evaluator using Groq API with `llama-3.3-70b-versatile` model. Builds a detailed system prompt from candidate profile, evaluates each job posting for relevance, rejects senior roles and 3+ year experience requirements, and returns confidence scores (0-100) with match reasons. Main method: `evaluate_jobs(jobs_list)`. |

#### Source Code - Utils Module

| File | Description |
|------|-------------|
| `src/utils/__init__.py` | Package exports for utility classes. Exports `JobTracker` for URL deduplication and `ExportManager` for file export functionality. |
| `src/utils/dedup.py` | `JobTracker` class for persistent URL deduplication. Stores seen job URLs in `data/seen_jobs.json` to avoid reprocessing the same jobs across multiple runs. Provides methods: `is_seen()`, `mark_seen()`, `mark_seen_batch()`, `filter_new_jobs()`, `get_seen_count()`, and `clear()`. |
| `src/utils/exporter.py` | `ExportManager` class for exporting evaluated jobs to CSV and JSON formats. Creates timestamped output files (`jobs_YYYYMMDD_HHMMSS.csv/json`) sorted by confidence score. CSV includes rank, score, title, company, location, platform, salary, match reasons, and apply URL. JSON contains full job data for programmatic access. |

#### Data & Output Files

| File | Description |
|------|-------------|
| `data/seen_jobs.json` | Auto-generated JSON file storing URLs of previously processed jobs. Used by `JobTracker` to skip duplicate jobs in subsequent scraping runs. Contains `{"seen_urls": [...]}` structure. |
| `output/jobs_*.csv` | Auto-generated CSV files with ranked job listings. Each row contains job details sorted by AI confidence score (highest first). Created after each successful pipeline run. |
| `output/jobs_*.json` | Auto-generated JSON files with complete job data including full descriptions. Useful for programmatic access, backup, or further analysis. Mirrors the CSV export with additional detail. |

#### Task Management Files

| File | Description |
|------|-------------|
| `tasks/todo.md` | Task tracker with phase-by-phase checklists. Documents completed phases (Foundation, Scraping, Agentic Filtering) with detailed reviews including files created, verification results, test run summaries, bug fixes, and key decisions. |
| `tasks/lessons.md` | Self-improvement log capturing mistakes and corrections during development. Contains rules like "Framework Strictness" (prefer plain Python over heavy frameworks) and "Scraping Discipline" (respect API limits). Updated after each correction to prevent repeat mistakes. |

---

## Setup Instructions

### Prerequisites

- Python 3.11 or higher
- pip package manager

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd job_radar
```

### Step 2: Install Dependencies

Using pip:

```bash
pip install python-jobspy groq playwright pydantic pandas python-dotenv pyyaml
```

Or using uv (recommended):

```bash
uv sync
```

### Step 3: Install Playwright Browsers

Playwright is required for scraping dynamic job sites:

```bash
playwright install
```

### Step 4: Configure Environment Variables

1. Copy the example file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your Groq API key:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

   You can obtain a Groq API key from [console.groq.com](https://console.groq.com).

### Step 5: Run the Agent

```bash
python -m src.main
```

---

## Configuration Guide

### IMPORTANT: Key Configuration Locations

All user-configurable settings are located in **`src/config/config.yaml`**.

#### 1. Roles & Target Locations

Edit the `search.roles` and `search.locations` sections in `src/config/config.yaml`:

```yaml
search:
  roles:
    - "Data Analyst"
    - "Data Scientist"
    - "Machine Learning Engineer"
    - "AI Engineer"
    - "Agentic AI Developer"
  locations:
    - "Remote"
    - "Bangalore"
    - "Hyderabad"
```

#### 2. Filter Conditions & Skills

Edit the `filtering` section in `src/config/config.yaml`:

```yaml
filtering:
  required_skills:
    - Python
    - Machine Learning
    - Deep Learning
  preferred_skills:
    - Power BI
    - LLMs (BERT, Mistral, QLoRA)
    - Transformers & Attention Mechanisms
    - RAG
    - Object Detection (YOLO, R-CNN)
    - Boosting Algorithms (XGBoost, LightGBM, CatBoost)
    - Dimensionality Reduction (PCA, t-SNE, Autoencoders)
    - LSTM
    - GRU
  exclude_keywords:
    - "Senior"
    - "Lead"
    - "Manager"
    - "Director"
    - "3+ years"
```

#### 3. Time Filter (hours_old)

Control how far back to look for jobs by editing `search.hours_old` in `src/config/config.yaml`:

```yaml
search:
  hours_old: 24  # Options: 24 (last day), 48 (2 days), 72 (3 days), 168 (7 days)
```

| Value | Time Window |
|-------|-------------|
| 24 | Jobs posted in the last 24 hours |
| 48 | Jobs posted in the last 2 days |
| 72 | Jobs posted in the last 3 days |
| 168 | Jobs posted in the last 7 days |

#### 4. Max Scraping Jobs (results_wanted)

**Location:** `src/main.py` - Line 67

Control the number of jobs fetched per role/location combination to avoid rate limiting:

```python
result = run_scrapers(
    config=config,
    results_per_role=2,  # <-- CHANGE THIS VALUE
    tracker=tracker,
)
```

| Value | Use Case |
|-------|----------|
| 2-5 | Testing and development (low LLM token usage) |
| 10-20 | Normal operation |
| 50+ | Production use (may trigger rate limits) |

#### 5. Platforms

Edit the `platforms` section in `src/config/config.yaml`:

```yaml
platforms:
  - indeed
  - linkedin
  - naukri
  - zip_recruiter
  - glassdoor
```

---

## Usage

### Basic Usage

Run the complete pipeline:

```bash
python -m src.main
```

### Pipeline Output

The pipeline executes in three phases:

```
==================================================
Job Radar - Autonomous Job Scraping Agent
==================================================

Target Roles: Data Analyst, Data Scientist, Machine Learning Engineer, AI Engineer, Agentic AI Developer
Locations: Remote, Bangalore, Hyderabad
Experience: 0-1 years
Platforms: indeed, linkedin, naukri, zip_recruiter, glassdoor
Time Filter: Last 24 hours

[OK] GROQ_API_KEY is configured

==================================================
Phase 2: Running Scrapers
==================================================
[TRACKER] Previously seen jobs: 0

[SCRAPING] 'Data Analyst' in 'Remote'...
  [FOUND] 6 jobs
...

[SUMMARY] Total scraped: 70, New: 70, Seen: 0

==================================================
Phase 3: AI Filtering with Groq
==================================================
[EVALUATOR] Evaluating 70 jobs...
  [EVALUATING 1/70] Data Analyst...
    [ELIGIBLE] Score: 75/100
  [EVALUATING 2/70] Senior Data Scientist...
    [REJECTED] Job title contains 'Senior'

[RESULT] 60 jobs passed AI filter

==================================================
Exporting Results
==================================================
[EXPORT] Created output/jobs_20260222_120000.csv with 60 jobs
[EXPORT] Created output/jobs_20260222_120000.json with 60 jobs

==================================================
Pipeline Complete
==================================================
Jobs Scraped: 70
Jobs Passed AI Filter: 60
Jobs Rejected: 10
Total Seen Jobs: 60
```

### Clearing Seen Jobs

To re-process previously seen jobs:

```bash
python -c "from src.utils import JobTracker; JobTracker().clear()"
```

---

## Output Files

### CSV Format

Location: `output/jobs_YYYYMMDD_HHMMSS.csv`

| Column | Description |
|--------|-------------|
| Rank | Position in ranked list (1 = best match) |
| Score | AI confidence score (0-100) |
| Title | Job title |
| Company | Company name |
| Location | Job location |
| Platform | Source platform |
| Salary | Salary information if available |
| Match Reasons | Semicolon-separated list of match reasons |
| Posted Date | Date job was posted |
| Apply URL | Direct link to job posting |

### JSON Format

Location: `output/jobs_YYYYMMDD_HHMMSS.json`

Contains full job data including complete descriptions, suitable for programmatic access.

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `GROQ_API_KEY not found` | Create `.env` file from `.env.example` and add your API key |
| `No module named 'jobspy'` | Run `pip install python-jobspy` |
| `No jobs found` | Increase `hours_old` in config.yaml or check internet connection |
| Rate limiting errors | Reduce `results_per_role` in main.py |
| Playwright errors | Run `playwright install` |

### Getting Help

1. Check the `tasks/todo.md` file for known issues and phase reviews
2. Review `architecture.md` for technical details
3. Check the console output for specific error messages

---

## License

This project is for personal use. Please respect the terms of service of the job platforms being scraped.