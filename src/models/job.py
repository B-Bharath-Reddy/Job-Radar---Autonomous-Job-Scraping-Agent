"""Pydantic models for job postings and filtering criteria.

This module defines the data structures used throughout the application
for representing job postings, filter criteria, and scraping results.
All models use Pydantic v2 for validation and serialization.

Classes:
    JobPosting: Represents a single job posting with all relevant information.
    JobFilterCriteria: Criteria for filtering and ranking job postings.
    ScrapedJobsResult: Wrapper for scraped job results with metadata.

Example:
    >>> from src.models import JobPosting
    >>> job = JobPosting(
    ...     title="Data Analyst",
    ...     company="Acme Corp",
    ...     location="Remote",
    ...     url="https://example.com/job/123",
    ...     platform="indeed"
    ... )
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class JobPosting(BaseModel):
    """Represents a single job posting with all relevant information.
    
    This model captures all the data extracted from job scraping platforms,
    along with AI-generated evaluation fields populated during filtering.
    
    Attributes:
        title (str): Job title.
        company (str): Company name.
        location (str): Job location (may include "Remote" or hybrid info).
        salary (Optional[str]): Salary range or amount, if available.
        url (str): Direct URL to the job posting.
        description (Optional[str]): Full job description text.
        platform (str): Source platform (indeed, linkedin, naukri, etc.).
        posted_date (Optional[datetime]): Date when job was posted.
        confidence_score (Optional[float]): AI confidence score for job match
            (0.0 to 1.0), populated during Phase 3 evaluation.
        match_reasons (list[str]): Reasons why this job matches the criteria,
            populated during Phase 3 evaluation.
    
    Example:
        >>> job = JobPosting(
        ...     title="ML Engineer",
        ...     company="TechCorp",
        ...     location="Bangalore",
        ...     url="https://naukri.com/job/123",
        ...     platform="naukri"
        ... )
        >>> job.confidence_score = 0.85
        >>> job.match_reasons = ["Python required", "Entry-level position"]
    """
    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    location: str = Field(..., description="Job location")
    salary: Optional[str] = Field(None, description="Salary range or amount")
    url: str = Field(..., description="URL to the job posting")
    description: Optional[str] = Field(None, description="Full job description")
    platform: str = Field(..., description="Source platform (indeed, linkedin, naukri)")
    posted_date: Optional[datetime] = Field(None, description="Date when job was posted")

    # AI evaluation fields (populated in Phase 3)
    confidence_score: Optional[float] = Field(
        None, 
        ge=0.0, 
        le=1.0, 
        description="AI confidence score for job match (0.0 to 1.0)"
    )
    match_reasons: list[str] = Field(
        default_factory=list, 
        description="Reasons why this job matches the criteria"
    )

    class Config:
        """Pydantic configuration for JobPosting model."""
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class JobFilterCriteria(BaseModel):
    """Criteria for filtering and ranking job postings.
    
    Defines the skills and keywords used to evaluate job postings.
    This model is used by the LLM evaluator to score and filter jobs.
    
    Attributes:
        required_skills (list[str]): Skills that must be present in the job.
            Jobs missing these skills may receive lower scores.
        preferred_skills (list[str]): Skills that are nice to have.
            Jobs with these skills receive higher scores.
        exclude_keywords (list[str]): Keywords that should exclude a job.
            Jobs containing these keywords are rejected immediately.
    
    Example:
        >>> criteria = JobFilterCriteria(
        ...     required_skills=["Python", "Machine Learning"],
        ...     preferred_skills=["Docker", "AWS"],
        ...     exclude_keywords=["Senior", "Lead"]
        ... )
    """
    required_skills: list[str] = Field(
        default_factory=list,
        description="Skills that must be present in the job"
    )
    preferred_skills: list[str] = Field(
        default_factory=list,
        description="Skills that are nice to have"
    )
    exclude_keywords: list[str] = Field(
        default_factory=list,
        description="Keywords that should exclude a job"
    )

    class Config:
        """Pydantic configuration for JobFilterCriteria model."""
        json_schema_extra = {
            "example": {
                "required_skills": ["Python", "Machine Learning"],
                "preferred_skills": ["Docker", "AWS"],
                "exclude_keywords": ["Senior", "Lead", "Manager"]
            }
        }


class ScrapedJobsResult(BaseModel):
    """Wrapper for scraped job results with metadata.
    
    Contains the list of jobs returned from a scraping operation,
    along with metadata about when the scrape was performed and
    which platform was targeted.
    
    Attributes:
        jobs (list[JobPosting]): List of scraped job postings.
        total_count (int): Total number of jobs scraped.
        scrape_timestamp (datetime): When the scrape was performed.
        platform (Optional[str]): Platform that was scraped, if single platform.
    
    Example:
        >>> result = ScrapedJobsResult(
        ...     jobs=[job1, job2, job3],
        ...     total_count=3,
        ...     platform="indeed"
        ... )
        >>> print(f"Scraped {result.total_count} jobs")
    """
    jobs: list[JobPosting] = Field(
        default_factory=list,
        description="List of scraped job postings"
    )
    total_count: int = Field(
        default=0,
        description="Total number of jobs scraped"
    )
    scrape_timestamp: datetime = Field(
        default_factory=datetime.now,
        description="When the scrape was performed"
    )
    platform: Optional[str] = Field(
        None,
        description="Platform that was scraped"
    )

    class Config:
        """Pydantic configuration for ScrapedJobsResult model."""
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }