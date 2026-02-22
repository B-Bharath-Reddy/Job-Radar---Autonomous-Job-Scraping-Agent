"""Job Radar - Autonomous Job Scraping Agent.

This package provides an intelligent job scraping and filtering system
that automatically finds and ranks job postings based on a candidate's
profile and skills.

Modules:
    main: Entry point for running the complete pipeline.
    config: Configuration management and validation.
    models: Pydantic data models for job postings.
    scrapers: Job scraping functionality using python-jobspy.
    agents: LLM-based job evaluation using Groq.
    utils: Utility functions for deduplication and export.

Example:
    >>> python -m src.main
"""

__version__ = "0.1.0"