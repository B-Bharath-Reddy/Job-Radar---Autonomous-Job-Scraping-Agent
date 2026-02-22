"""Configuration management for job search parameters.

This module provides Pydantic models for validating and loading
application configuration from YAML files. It defines the structure
for search parameters, filtering criteria, and platform settings.

Classes:
    SearchConfig: Search parameters including roles, locations, and experience.
    FilteringConfig: Filtering criteria for job matching.
    AppConfig: Complete application configuration container.

Functions:
    load_config: Load and validate configuration from YAML file.

Example:
    >>> from src.config import load_config
    >>> config = load_config()
    >>> print(config.search.roles)
    ['Data Analyst', 'Data Scientist', ...]
"""

import yaml
from pathlib import Path
from typing import Any

from pydantic import BaseModel


class SearchConfig(BaseModel):
    """Search parameters for job scraping.
    
    Defines the job search criteria including target roles, locations,
    experience level, and candidate eligibility information.
    
    Attributes:
        roles (list[str]): List of job titles to search for.
        locations (list[str]): List of locations to search in.
        experience_years (dict[str, int]): Min and max years of experience.
        batch_eligibility (int): Graduation year for eligibility.
        degree_background (str): Educational background of candidate.
        hours_old (int): Only fetch jobs posted within this many hours.
    """
    roles: list[str]
    locations: list[str]
    experience_years: dict[str, int]
    batch_eligibility: int
    degree_background: str
    hours_old: int = 168  # Default to 7 days if not specified


class FilteringConfig(BaseModel):
    """Filtering criteria for job matching.
    
    Defines the skills and keywords used to filter and rank job postings.
    Jobs are evaluated against these criteria by the LLM evaluator.
    
    Attributes:
        required_skills (list[str]): Skills that must be present in the job.
        preferred_skills (list[str]): Skills that are nice to have.
        exclude_keywords (list[str]): Keywords that should exclude a job.
    """
    required_skills: list[str]
    preferred_skills: list[str]
    exclude_keywords: list[str]


class AppConfig(BaseModel):
    """Complete application configuration.
    
    Container for all configuration settings including search parameters,
    filtering criteria, and platform settings.
    
    Attributes:
        search (SearchConfig): Job search parameters.
        filtering (FilteringConfig): Job filtering criteria.
        platforms (list[str]): List of platforms to scrape.
    """
    search: SearchConfig
    filtering: FilteringConfig
    platforms: list[str]


def load_config(config_path: str | Path = None) -> AppConfig:
    """Load configuration from YAML file.
    
    Reads and validates the application configuration from a YAML file,
    returning a typed AppConfig object with all settings.
    
    Args:
        config_path: Path to config.yaml file. Defaults to src/config/config.yaml
            if not specified.
    
    Returns:
        AppConfig: Validated configuration object with all settings.
    
    Raises:
        FileNotFoundError: If the config file does not exist.
        yaml.YAMLError: If the YAML file is malformed.
        ValidationError: If the configuration fails Pydantic validation.
    
    Example:
        >>> config = load_config()
        >>> config = load_config("path/to/custom_config.yaml")
    """
    if config_path is None:
        config_path = Path(__file__).parent / "config.yaml"
    else:
        config_path = Path(config_path)
    
    with open(config_path, "r") as f:
        data = yaml.safe_load(f)
    
    return AppConfig(**data)


__all__ = ["AppConfig", "SearchConfig", "FilteringConfig", "load_config"]