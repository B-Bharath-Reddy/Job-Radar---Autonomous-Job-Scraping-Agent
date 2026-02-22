"""Platform-specific scraping logic for job postings.

This package provides job scraping functionality using the python-jobspy
library to fetch job postings from multiple platforms including Indeed,
LinkedIn, Naukri, ZipRecruiter, and Glassdoor.

Functions:
    run_scrapers: Main function to scrape jobs from all configured platforms.
"""

from .jobspy_wrapper import run_scrapers

__all__ = ["run_scrapers"]