"""Utility functions for file deduplication and export logic.

This package provides utility classes for managing job posting data,
including deduplication tracking and export to various file formats.

Classes:
    JobTracker: Tracks seen job URLs for deduplication.
    ExportManager: Exports job postings to CSV and JSON formats.
"""

from .dedup import JobTracker
from .exporter import ExportManager

__all__ = ["JobTracker", "ExportManager"]