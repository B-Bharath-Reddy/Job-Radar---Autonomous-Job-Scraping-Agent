"""Filtering and ranking logic using LLMs.

This package provides AI-powered job evaluation using the Groq LLM API
to intelligently filter and rank job postings based on candidate criteria.

Classes:
    JobEvaluator: Evaluates job postings against candidate profile.
"""

from .filter_agent import JobEvaluator

__all__ = ["JobEvaluator"]