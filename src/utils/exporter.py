"""Export functionality for job postings to CSV and JSON formats.

This module provides the ExportManager class for exporting evaluated
job postings to various file formats. It supports CSV for easy viewing
and JSON for programmatic access to the full job data.

Classes:
    ExportManager: Manages export of job postings to CSV and JSON files.

Example:
    >>> from src.utils import ExportManager
    >>> exporter = ExportManager()
    >>> csv_path = exporter.export_to_csv(jobs)
    >>> json_path = exporter.export_to_json(jobs)
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.models import JobPosting


class ExportManager:
    """Manages export of job postings to various file formats.
    
    Provides functionality to export job postings to CSV and JSON formats,
    with automatic sorting by confidence score and timestamped filenames.
    
    Output files are saved to the output/ directory by default, with
    filenames in the format jobs_YYYYMMDD_HHMMSS.csv or .json.
    
    Attributes:
        output_dir (Path): Directory where output files are saved.
    
    Example:
        >>> exporter = ExportManager()
        >>> csv_path = exporter.export_to_csv(eligible_jobs)
        >>> print(f"Saved to {csv_path}")
    """

    def __init__(self, output_dir: str | Path = None):
        """Initialize the export manager.
        
        Args:
            output_dir: Directory for output files. Defaults to output/
                in the project root if not specified.
        
        Note:
            Creates the output directory if it doesn't exist.
        """
        if output_dir is None:
            # Default to output/ relative to project root
            project_root = Path(__file__).parent.parent.parent
            output_dir = project_root / "output"
        else:
            output_dir = Path(output_dir)
        
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_to_csv(
        self, 
        jobs: list[JobPosting], 
        filename: str = None,
        include_rejected: bool = False
    ) -> Path:
        """Export job postings to CSV file.
        
        Creates a CSV file with job postings sorted by confidence score
        in descending order. Each row contains job details including
        rank, score, title, company, location, and apply URL.
        
        Args:
            jobs: List of JobPosting objects to export.
            filename: Custom filename for the CSV file. Defaults to
                jobs_YYYYMMDD_HHMMSS.csv if not specified.
            include_rejected: If True, include jobs with confidence_score = 0.
                Default is False (only export eligible jobs).
        
        Returns:
            Path: Path to the created CSV file, or None if no jobs to export.
        
        Note:
            The CSV includes the following columns:
            - Rank: Position in the sorted list (1 = best match)
            - Score: Confidence score as percentage (0-100)
            - Title: Job title
            - Company: Company name
            - Location: Job location
            - Platform: Source platform
            - Salary: Salary information if available
            - Match Reasons: Semicolon-separated list of match reasons
            - Posted Date: Date job was posted
            - Apply URL: Direct link to job posting
        """
        if not jobs:
            print("[WARN] No jobs to export")
            return None
        
        # Generate filename with timestamp
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jobs_{timestamp}.csv"
        
        filepath = self.output_dir / filename
        
        # Filter out rejected jobs if needed
        if not include_rejected:
            jobs = [j for j in jobs if j.confidence_score > 0]
        
        # Sort by confidence score descending
        jobs = sorted(jobs, key=lambda j: j.confidence_score or 0, reverse=True)
        
        # Define CSV columns
        fieldnames = [
            "Rank",
            "Score",
            "Title",
            "Company",
            "Location",
            "Platform",
            "Salary",
            "Match Reasons",
            "Posted Date",
            "Apply URL",
        ]
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for rank, job in enumerate(jobs, 1):
                # Format match reasons as semicolon-separated string
                match_reasons = "; ".join(job.match_reasons) if job.match_reasons else ""
                
                # Format posted date
                posted_date = job.posted_date.strftime("%Y-%m-%d") if job.posted_date else ""
                
                # Format score
                score = int((job.confidence_score or 0) * 100)
                
                writer.writerow({
                    "Rank": rank,
                    "Score": score,
                    "Title": job.title,
                    "Company": job.company,
                    "Location": job.location,
                    "Platform": job.platform,
                    "Salary": job.salary or "",
                    "Match Reasons": match_reasons,
                    "Posted Date": posted_date,
                    "Apply URL": job.url,
                })
        
        print(f"[EXPORT] Created {filepath} with {len(jobs)} jobs")
        return filepath

    def export_to_json(
        self, 
        jobs: list[JobPosting], 
        filename: str = None,
        include_rejected: bool = False
    ) -> Path:
        """Export job postings to JSON file.
        
        Creates a JSON file with full job data including all fields,
        sorted by confidence score in descending order. Useful for
        programmatic access or backup purposes.
        
        Args:
            jobs: List of JobPosting objects to export.
            filename: Custom filename for the JSON file. Defaults to
                jobs_YYYYMMDD_HHMMSS.json if not specified.
            include_rejected: If True, include jobs with confidence_score = 0.
                Default is False (only export eligible jobs).
        
        Returns:
            Path: Path to the created JSON file, or None if no jobs to export.
        """
        import json
        
        if not jobs:
            print("[WARN] No jobs to export")
            return None
        
        # Generate filename with timestamp
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jobs_{timestamp}.json"
        
        filepath = self.output_dir / filename
        
        # Filter out rejected jobs if needed
        if not include_rejected:
            jobs = [j for j in jobs if j.confidence_score > 0]
        
        # Sort by confidence score descending
        jobs = sorted(jobs, key=lambda j: j.confidence_score or 0, reverse=True)
        
        # Convert to dict format
        jobs_data = {
            "export_timestamp": datetime.now().isoformat(),
            "total_jobs": len(jobs),
            "jobs": [job.model_dump(mode="json") for job in jobs]
        }
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(jobs_data, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"[EXPORT] Created {filepath} with {len(jobs)} jobs")
        return filepath

    def get_latest_csv(self) -> Optional[Path]:
        """Get the most recent CSV file in the output directory.
        
        Returns:
            Path: Path to the most recently modified CSV file matching
                the pattern jobs_*.csv, or None if no files exist.
        """
        csv_files = list(self.output_dir.glob("jobs_*.csv"))
        if not csv_files:
            return None
        return max(csv_files, key=lambda p: p.stat().st_mtime)


__all__ = ["ExportManager"]