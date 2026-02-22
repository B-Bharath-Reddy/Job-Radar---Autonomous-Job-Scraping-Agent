"""Pydantic models for job postings and filtering criteria.

This package defines the data structures used throughout the application
for representing job postings, filter criteria, and scraping results.

Classes:
    JobPosting: Represents a single job posting.
    JobFilterCriteria: Criteria for filtering job postings.
    ScrapedJobsResult: Container for scraped job results.
"""

from .job import JobPosting, JobFilterCriteria, ScrapedJobsResult

__all__ = ["JobPosting", "JobFilterCriteria", "ScrapedJobsResult"]