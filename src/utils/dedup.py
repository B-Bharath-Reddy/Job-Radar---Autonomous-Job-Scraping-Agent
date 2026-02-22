"""Deduplication logic for tracking seen job postings.

This module provides the JobTracker class for maintaining a persistent
record of job URLs that have already been processed, preventing duplicate
job postings from being evaluated multiple times.

Classes:
    JobTracker: Tracks seen job URLs in a JSON file for deduplication.

Example:
    >>> from src.utils import JobTracker
    >>> tracker = JobTracker()
    >>> if not tracker.is_seen(job_url):
    ...     tracker.mark_seen(job_url)
    ...     process_job(job)
"""

import json
from pathlib import Path
from typing import Optional


class JobTracker:
    """Tracks seen job URLs to avoid duplicate processing.
    
    Maintains a persistent record of job URLs in a JSON file, allowing
    the application to skip jobs that have already been processed in
    previous runs.
    
    The tracker stores URLs in data/seen_jobs.json by default, creating
    the file and directory structure if they don't exist.
    
    Attributes:
        storage_path (Path): Path to the JSON file storing seen URLs.
        _seen_urls (set[str]): In-memory set of URLs for fast lookup.
    
    Example:
        >>> tracker = JobTracker()
        >>> tracker.mark_seen("https://indeed.com/job/123")
        >>> tracker.is_seen("https://indeed.com/job/123")
        True
        >>> tracker.get_seen_count()
        1
    """

    def __init__(self, storage_path: str | Path = None):
        """Initialize the job tracker.
        
        Args:
            storage_path: Path to seen_jobs.json file. Defaults to
                data/seen_jobs.json in the project root if not specified.
        
        Note:
            Creates the storage file and parent directories if they
            don't exist. Loads existing URLs into memory on initialization.
        """
        if storage_path is None:
            # Default to data/seen_jobs.json relative to project root
            project_root = Path(__file__).parent.parent.parent
            storage_path = project_root / "data" / "seen_jobs.json"
        else:
            storage_path = Path(storage_path)
        
        self.storage_path = storage_path
        self._seen_urls: set[str] = set()
        self._load()

    def _load(self) -> None:
        """Load seen URLs from storage file.
        
        Reads the JSON file and populates the in-memory set of URLs.
        Creates an empty set if the file doesn't exist.
        """
        if self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                self._seen_urls = set(data.get("seen_urls", []))
        else:
            self._seen_urls = set()
            # Create parent directory if needed
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)

    def _save(self) -> None:
        """Save seen URLs to storage file.
        
        Writes the current set of URLs to the JSON file, creating
        parent directories if they don't exist.
        """
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(
                {"seen_urls": list(self._seen_urls)}, 
                f, 
                indent=2,
                ensure_ascii=False
            )

    def is_seen(self, url: str) -> bool:
        """Check if a job URL has already been processed.
        
        Args:
            url: Job posting URL to check.
        
        Returns:
            bool: True if URL has been seen before, False otherwise.
        
        Example:
            >>> tracker.is_seen("https://indeed.com/job/123")
            False
        """
        return url in self._seen_urls

    def mark_seen(self, url: str) -> None:
        """Mark a job URL as seen and save to storage.
        
        Args:
            url: Job posting URL to mark as seen.
        
        Note:
            This method triggers a file write operation. For batch
            operations, use mark_seen_batch() instead.
        """
        self._seen_urls.add(url)
        self._save()

    def mark_seen_batch(self, urls: list[str]) -> None:
        """Mark multiple URLs as seen and save to storage.
        
        Args:
            urls: List of job posting URLs to mark as seen.
        
        Note:
            More efficient than calling mark_seen() multiple times,
            as it only performs one file write operation.
        """
        for url in urls:
            self._seen_urls.add(url)
        self._save()

    def filter_new_jobs(self, jobs: list) -> list:
        """Filter a list of jobs to return only new (unseen) ones.
        
        Args:
            jobs: List of JobPosting objects to filter.
        
        Returns:
            list: List of JobPosting objects that haven't been seen.
                The original list is not modified.
        
        Example:
            >>> new_jobs = tracker.filter_new_jobs(all_jobs)
            >>> print(f"Found {len(new_jobs)} new jobs")
        """
        new_jobs = []
        for job in jobs:
            if not self.is_seen(job.url):
                new_jobs.append(job)
        return new_jobs

    def get_seen_count(self) -> int:
        """Get the count of seen URLs.
        
        Returns:
            int: Number of URLs that have been recorded as seen.
        """
        return len(self._seen_urls)

    def clear(self) -> None:
        """Clear all seen URLs from storage.
        
        Removes all URLs from both memory and the storage file.
        Use with caution - this operation cannot be undone.
        """
        self._seen_urls = set()
        self._save()


__all__ = ["JobTracker"]