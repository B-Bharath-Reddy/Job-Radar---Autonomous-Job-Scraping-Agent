"""LLM-based job filtering and evaluation agent.

This module provides AI-powered job evaluation using the Groq LLM API.
It evaluates job postings against a candidate profile and filters out
positions that do not match the specified criteria.

Classes:
    JobEvaluator: Main class for evaluating job postings using LLM.

Example:
    >>> from src.agents import JobEvaluator
    >>> evaluator = JobEvaluator()
    >>> eligible_jobs = evaluator.evaluate_jobs(jobs_list)
"""

import json
import os
from typing import Optional

from groq import Groq

from src.config import AppConfig, load_config
from src.models import JobPosting


class JobEvaluator:
    """Evaluates job postings using Groq LLM for intelligent filtering.
    
    This class uses the Groq API to evaluate job postings against a
    candidate's profile, skills, and experience level. It provides
    structured scoring and rejection reasons for each job.
    
    Attributes:
        config (AppConfig): Application configuration containing candidate profile.
        api_key (str): Groq API key for authentication.
        client (Groq): Groq API client instance.
        _system_prompt (str): System prompt built from configuration.
    
    Example:
        >>> evaluator = JobEvaluator(config=my_config)
        >>> job = JobPosting(title="Data Analyst", ...)
        >>> evaluated = evaluator.evaluate_job(job)
        >>> print(evaluated.confidence_score)
        0.75
    """

    def __init__(self, config: AppConfig = None, api_key: str = None):
        """Initialize the job evaluator.
        
        Args:
            config: Application configuration. Loads default from config.yaml if None.
            api_key: Groq API key. Uses GROQ_API_KEY environment variable if None.
        
        Raises:
            ValueError: If GROQ_API_KEY is not found in environment or parameters.
        """
        self.config = config or load_config()
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found. Set it in .env file or pass api_key parameter.")
        
        self.client = Groq(api_key=self.api_key)
        self._system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        """Build the system prompt from configuration.
        
        Constructs a detailed system prompt incorporating the candidate's
        profile, required skills, preferred skills, and exclusion keywords.
        
        Returns:
            str: Formatted system prompt for the LLM.
        """
        search = self.config.search
        filtering = self.config.filtering
        
        prompt = f"""You are a strict technical recruiter evaluating job postings for a fresher candidate.

CANDIDATE PROFILE:
- Experience Level: {search.experience_years['min']}-{search.experience_years['max']} years (FRESHER/ENTRY LEVEL)
- Batch Eligibility: {search.batch_eligibility}
- Degree Background: {search.degree_background}

REQUIRED SKILLS (must have at least 2):
{self._format_list(filtering.required_skills)}

PREFERRED SKILLS (bonus points):
{self._format_list(filtering.preferred_skills)}

EXCLUDE KEYWORDS (instant rejection if found):
{self._format_list(filtering.exclude_keywords)}

EVALUATION RULES:
1. INSTANT REJECTION if job requires 3+ years of experience
2. INSTANT REJECTION if job title contains: Senior, Lead, Manager, Director
3. INSTANT REJECTION if job description mentions "3+ years", "5+ years", "7+ years"
4. Candidate is a FRESHER - reject mid/senior level positions
5. Score based on skill match with required and preferred skills
6. Consider the candidate's Mechanical Engineering background as acceptable for data roles

OUTPUT FORMAT:
You MUST respond with ONLY a valid JSON object (no markdown, no explanation):
{{
    "is_eligible": true/false,
    "confidence_score": 0-100,
    "match_reasons": ["reason1", "reason2", ...]
}}

SCORING GUIDE:
- 0-30: Poor match, missing required skills
- 31-50: Below average, some skills match but significant gaps
- 51-70: Average match, meets minimum requirements
- 71-85: Good match, has most required and some preferred skills
- 86-100: Excellent match, perfect fit for fresher role

Be strict but fair. A fresher with self-taught ML/DL skills should be considered for entry-level roles."""
        
        return prompt

    def _format_list(self, items: list[str]) -> str:
        """Format a list of items for the prompt.
        
        Args:
            items: List of strings to format.
        
        Returns:
            str: Bullet-formatted string with each item on a new line.
        """
        return "\n".join(f"- {item}" for item in items)

    def evaluate_job(self, job: JobPosting) -> JobPosting:
        """Evaluate a single job posting and update it with AI scores.
        
        Sends the job details to the Groq LLM for evaluation and updates
        the JobPosting object with confidence_score and match_reasons.
        
        Args:
            job: JobPosting object to evaluate.
        
        Returns:
            JobPosting: The same job object with updated confidence_score
                and match_reasons fields. Rejected jobs have confidence_score=0.
        """
        if not job.description:
            # No description to evaluate - mark as low confidence
            job.confidence_score = 0.3
            job.match_reasons = ["No job description available for evaluation"]
            return job
        
        try:
            # Build user message with job details
            user_message = f"""Evaluate this job posting:

TITLE: {job.title}
COMPANY: {job.company}
LOCATION: {job.location}
SALARY: {job.salary or 'Not specified'}

JOB DESCRIPTION:
{job.description[:3000]}

Respond with ONLY the JSON object, no other text."""

            # Call Groq API
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": self._system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.1,  # Low temperature for consistent outputs
                max_tokens=500,
            )
            
            # Parse response
            content = response.choices[0].message.content.strip()
            
            # Try to extract JSON from response
            result = self._parse_json_response(content)
            
            if result:
                # Update job with evaluation results
                job.confidence_score = result.get("confidence_score", 0) / 100.0
                job.match_reasons = result.get("match_reasons", [])
                
                # If not eligible, set confidence to 0
                if not result.get("is_eligible", False):
                    job.confidence_score = 0.0
                    if not job.match_reasons:
                        job.match_reasons = ["Rejected by AI filter"]
            else:
                # Failed to parse - give low confidence
                job.confidence_score = 0.2
                job.match_reasons = ["Failed to parse AI evaluation"]
                
        except Exception as e:
            print(f"  [ERROR] LLM evaluation failed for '{job.title}': {e}")
            job.confidence_score = 0.1
            job.match_reasons = [f"Evaluation error: {str(e)[:50]}"]
        
        return job

    def _parse_json_response(self, content: str) -> Optional[dict]:
        """Parse JSON from LLM response, handling various formats.
        
        The LLM may return JSON in different formats: plain JSON,
        wrapped in markdown code blocks, or embedded in text.
        This method handles all these cases.
        
        Args:
            content: Raw response content from LLM.
        
        Returns:
            dict: Parsed JSON dictionary, or None if parsing fails.
        """
        # Try direct parse first
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass
        
        # Try to extract JSON from markdown code blocks
        if "```json" in content:
            try:
                start = content.index("```json") + 7
                end = content.index("```", start)
                return json.loads(content[start:end].strip())
            except (ValueError, json.JSONDecodeError):
                pass
        
        # Try to find JSON object in response
        if "{" in content and "}" in content:
            try:
                start = content.index("{")
                end = content.rindex("}") + 1
                return json.loads(content[start:end])
            except (ValueError, json.JSONDecodeError):
                pass
        
        return None

    def evaluate_jobs(self, jobs: list[JobPosting], verbose: bool = True) -> list[JobPosting]:
        """Evaluate multiple jobs and return only eligible ones.
        
        Iterates through a list of jobs, evaluates each one, and returns
        only those that pass the AI filter (confidence_score > 0).
        
        Args:
            jobs: List of JobPosting objects to evaluate.
            verbose: If True, print progress messages for each job.
        
        Returns:
            list[JobPosting]: List of eligible jobs with confidence_score > 0.
                Each job includes updated confidence_score and match_reasons.
        """
        eligible_jobs = []
        
        for i, job in enumerate(jobs, 1):
            if verbose:
                print(f"  [EVALUATING {i}/{len(jobs)}] {job.title[:50]}...")
            
            evaluated_job = self.evaluate_job(job)
            
            if evaluated_job.confidence_score > 0:
                eligible_jobs.append(evaluated_job)
                if verbose:
                    score = int(evaluated_job.confidence_score * 100)
                    print(f"    [ELIGIBLE] Score: {score}/100")
            else:
                if verbose:
                    print(f"    [REJECTED] {evaluated_job.match_reasons[0] if evaluated_job.match_reasons else 'Unknown reason'}")
        
        return eligible_jobs


__all__ = ["JobEvaluator"]