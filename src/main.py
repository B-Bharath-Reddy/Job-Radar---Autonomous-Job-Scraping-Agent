"""Main entry point for Job Radar - Autonomous Job Scraping Agent.

This module orchestrates the complete job scraping pipeline:
    1. Load configuration from YAML file
    2. Run scrapers to fetch job postings from multiple platforms
    3. Deduplicate jobs against previously seen postings
    4. Evaluate jobs using Groq LLM for relevance filtering
    5. Export eligible jobs to CSV and JSON formats

Usage:
    python -m src.main

Environment Variables:
    GROQ_API_KEY: API key for Groq LLM service (required for Phase 3 filtering)
"""

import os
from dotenv import load_dotenv

from src.config import load_config
from src.scrapers import run_scrapers
from src.utils import JobTracker, ExportManager
from src.agents import JobEvaluator


def main() -> None:
    """Execute the complete job scraping and filtering pipeline.
    
    The pipeline consists of three main phases:
        - Phase 2: Scraping - Fetch jobs from configured platforms
        - Phase 3: AI Filtering - Evaluate jobs using Groq LLM
        - Export: Save eligible jobs to CSV and JSON files
    
    Returns:
        None. Results are printed to console and exported to files.
    
    Raises:
        ValueError: If GROQ_API_KEY is not configured (handled gracefully).
    """
    # Load environment variables
    load_dotenv()
    
    # Load configuration
    config = load_config()
    
    print("=" * 50)
    print("Job Radar - Autonomous Job Scraping Agent")
    print("=" * 50)
    print(f"\nTarget Roles: {', '.join(config.search.roles)}")
    print(f"Locations: {', '.join(config.search.locations)}")
    print(f"Experience: {config.search.experience_years['min']}-{config.search.experience_years['max']} years")
    print(f"Platforms: {', '.join(config.platforms)}")
    print(f"Time Filter: Last {config.search.hours_old} hours")
    
    # Check for API key
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key and groq_key != "your_groq_api_key_here":
        print(f"\n[OK] GROQ_API_KEY is configured")
    else:
        print(f"\n[!] GROQ_API_KEY not set - create .env file from .env.example")
        print("[!] Cannot proceed with Phase 3 filtering without API key")
        return
    
    # ============================================================
    # Phase 2: Scraping
    # ============================================================
    print("\n" + "=" * 50)
    print("Phase 2: Running Scrapers")
    print("=" * 50)
    
    # Initialize tracker
    tracker = JobTracker()
    print(f"[TRACKER] Previously seen jobs: {tracker.get_seen_count()}")
    
    # Run scrapers with low limit for testing (2 jobs per role for LLM token savings)
    result = run_scrapers(
        config=config,
        results_per_role=2,  # Low limit for testing with LLM
        tracker=tracker,
    )
    
    print("\n" + "-" * 50)
    print(f"Scraping Results: {result.total_count} new jobs found")
    print("-" * 50)
    
    if not result.jobs:
        print("\n[INFO] No new jobs found. Exiting.")
        return
    
    # ============================================================
    # Phase 3: Agentic Filtering
    # ============================================================
    print("\n" + "=" * 50)
    print("Phase 3: AI Filtering with Groq")
    print("=" * 50)
    
    try:
        # Initialize evaluator
        evaluator = JobEvaluator(config=config)
        
        print(f"\n[EVALUATOR] Evaluating {len(result.jobs)} jobs...")
        eligible_jobs = evaluator.evaluate_jobs(result.jobs, verbose=True)
        
        print(f"\n[RESULT] {len(eligible_jobs)} jobs passed AI filter")
        
    except ValueError as e:
        print(f"\n[ERROR] {e}")
        print("[INFO] Proceeding without AI filtering - exporting all jobs")
        eligible_jobs = result.jobs
    
    # ============================================================
    # Export Results
    # ============================================================
    print("\n" + "=" * 50)
    print("Exporting Results")
    print("=" * 50)
    
    # Initialize export manager
    exporter = ExportManager()
    
    # Export eligible jobs to CSV
    if eligible_jobs:
        csv_path = exporter.export_to_csv(eligible_jobs)
        
        # Also export to JSON for backup
        json_path = exporter.export_to_json(eligible_jobs)
        
        print(f"\n[SUCCESS] Exported {len(eligible_jobs)} eligible jobs")
        print(f"[CSV] {csv_path}")
        print(f"[JSON] {json_path}")
        
        # Print top jobs summary
        print("\n" + "-" * 50)
        print("Top Job Matches:")
        print("-" * 50)
        sorted_jobs = sorted(eligible_jobs, key=lambda j: j.confidence_score or 0, reverse=True)
        for i, job in enumerate(sorted_jobs[:5], 1):
            score = int((job.confidence_score or 0) * 100)
            print(f"\n{i}. [{score}%] {job.title}")
            print(f"   Company: {job.company}")
            print(f"   Location: {job.location}")
            if job.match_reasons:
                print(f"   Reasons: {', '.join(job.match_reasons[:3])}")
    else:
        print("\n[INFO] No eligible jobs to export")
    
    # ============================================================
    # Summary
    # ============================================================
    print("\n" + "=" * 50)
    print("Pipeline Complete")
    print("=" * 50)
    print(f"Jobs Scraped: {result.total_count}")
    print(f"Jobs Passed AI Filter: {len(eligible_jobs)}")
    print(f"Jobs Rejected: {result.total_count - len(eligible_jobs)}")
    print(f"Total Seen Jobs: {tracker.get_seen_count()}")


if __name__ == "__main__":
    main()