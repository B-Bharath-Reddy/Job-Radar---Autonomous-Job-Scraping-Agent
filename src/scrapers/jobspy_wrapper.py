"""Wrapper for python-jobspy library to scrape job postings.

This module provides a unified interface for scraping job postings from
multiple platforms including Indeed, LinkedIn, Naukri, ZipRecruiter, and
Glassdoor using the python-jobspy library.

Functions:
    run_scrapers: Main function to run scrapers across all configured platforms.

Constants:
    PLATFORM_MAP: Mapping from config platform names to jobspy platform names.

Example:
    >>> from src.scrapers import run_scrapers
    >>> from src.config import load_config
    >>> config = load_config()
    >>> result = run_scrapers(config=config, results_per_role=5)
    >>> print(f"Found {result.total_count} jobs")
"""

from datetime import datetime
from typing import Optional

from jobspy import scrape_jobs

from src.config import AppConfig, load_config
from src.models import JobPosting, ScrapedJobsResult
from src.utils.dedup import JobTracker


# Platform mapping from config names to jobspy names
PLATFORM_MAP = {
    "indeed": "indeed",
    "linkedin": "linkedin", 
    "naukri": "naukri",
    "zip_recruiter": "zip_recruiter",
    "glassdoor": "glassdoor",
    "google": "google",
}


def run_scrapers(
    config: AppConfig = None,
    results_per_role: int = 5,
    tracker: JobTracker = None,
) -> ScrapedJobsResult:
    """Run job scrapers for all configured roles and locations.
    
    Iterates through all role/location combinations defined in the config
    and scrapes jobs from each configured platform. Results are deduplicated
    against previously seen job URLs.
    
    Args:
        config: Application configuration containing roles, locations,
            platforms, and hours_old settings. Loads default if None.
        results_per_role: Maximum number of results to fetch per role/location
            combination. Lower values reduce API load and LLM token usage.
            Default is 5.
        tracker: JobTracker instance for URL deduplication. Creates new
            instance if None.
    
    Returns:
        ScrapedJobsResult: Container with list of new (unseen) JobPosting
            objects and metadata about the scrape operation.
    
    Note:
        The results_per_role parameter controls how many jobs are fetched
        per role/location combination. To avoid rate limiting and reduce
        LLM token costs, keep this value low (2-10) for testing.
        Increase for production use.
    
    Example:
        >>> result = run_scrapers(
        ...     config=my_config,
        ...     results_per_role=10,
        ...     tracker=JobTracker()
        ... )
        >>> for job in result.jobs:
        ...     print(job.title)
    """
    if config is None:
        config = load_config()
    
    if tracker is None:
        tracker = JobTracker()
    
    all_jobs: list[JobPosting] = []
    
    # Map platforms to jobspy format
    jobspy_platforms = []
    for platform in config.platforms:
        platform_lower = platform.lower()
        if platform_lower in PLATFORM_MAP:
            jobspy_platforms.append(PLATFORM_MAP[platform_lower])
        else:
            print(f"[WARN] Unknown platform: {platform}")
    
    if not jobspy_platforms:
        print("[ERROR] No valid platforms configured")
        return ScrapedJobsResult(jobs=[], total_count=0)
    
    # Scrape for each role
    for role in config.search.roles:
        for location in config.search.locations:
            print(f"\n[SCRAPING] '{role}' in '{location}'...")
            
            try:
                df = scrape_jobs(
                    site_name=jobspy_platforms,
                    search_term=role,
                    location=location,
                    results_wanted=results_per_role,
                    hours_old=config.search.hours_old,  # From config (default 24 hours)
                    verbose=0,  # Reduce output noise
                )
                
                if df.empty:
                    print(f"  [INFO] No jobs found for '{role}' in '{location}'")
                    continue
                
                print(f"  [FOUND] {len(df)} jobs")
                
                # Convert DataFrame rows to JobPosting objects
                for _, row in df.iterrows():
                    job = _dataframe_row_to_jobposting(row)
                    if job:
                        all_jobs.append(job)
                        
            except Exception as e:
                print(f"  [ERROR] Scraping failed: {e}")
                continue
    
    # Filter out already seen jobs
    new_jobs = tracker.filter_new_jobs(all_jobs)
    
    # Mark new jobs as seen
    if new_jobs:
        tracker.mark_seen_batch([job.url for job in new_jobs])
    
    print(f"\n[SUMMARY] Total scraped: {len(all_jobs)}, New: {len(new_jobs)}, Seen: {len(all_jobs) - len(new_jobs)}")
    
    return ScrapedJobsResult(
        jobs=new_jobs,
        total_count=len(new_jobs),
        scrape_timestamp=datetime.now(),
    )


def _dataframe_row_to_jobposting(row) -> Optional[JobPosting]:
    """Convert a pandas DataFrame row to a JobPosting object.
    
    Handles data type conversions and NaN values from the jobspy library,
    ensuring clean data for the Pydantic model.
    
    Args:
        row: pandas Series from jobspy DataFrame containing job data.
    
    Returns:
        JobPosting: Validated job posting object, or None if conversion fails.
    """
    try:
        import pandas as pd
        
        # Handle date_posted - check for NaN/NaT
        posted_date = row.get("date_posted")
        if pd.isna(posted_date):
            posted_date = None
        
        job = JobPosting(
            title=str(row.get("title", "Unknown Title")),
            company=str(row.get("company", "Unknown Company")),
            location=str(row.get("location", "Unknown Location")),
            salary=_extract_salary(row),
            url=str(row.get("job_url", "")),
            description=str(row.get("description", "")) if row.get("description") and not pd.isna(row.get("description")) else None,
            platform=str(row.get("site", "unknown")).lower(),
            posted_date=posted_date,
        )
        return job
    except Exception as e:
        print(f"  [WARN] Failed to convert job: {e}")
        return None


def _extract_salary(row) -> Optional[str]:
    """Extract and format salary information from jobspy row.
    
    Combines min_amount, max_amount, currency, and interval fields
    into a human-readable salary string.
    
    Args:
        row: pandas Series from jobspy DataFrame.
    
    Returns:
        str: Formatted salary string (e.g., "USD 100,000 - 150,000 (yearly)"),
            or None if no salary data is available.
    """
    min_amount = row.get("min_amount")
    max_amount = row.get("max_amount")
    currency = row.get("currency", "USD")
    interval = row.get("interval", "yearly")
    
    if min_amount is None and max_amount is None:
        return None
    
    parts = []
    if min_amount is not None:
        parts.append(f"{min_amount:,.0f}")
    if max_amount is not None:
        parts.append(f"{max_amount:,.0f}")
    
    salary_str = " - ".join(parts) if len(parts) > 1 else parts[0]
    
    if currency:
        salary_str = f"{currency} {salary_str}"
    if interval:
        salary_str = f"{salary_str} ({interval})"
    
    return salary_str


__all__ = ["run_scrapers"]