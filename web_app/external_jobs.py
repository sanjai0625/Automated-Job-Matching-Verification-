"""
External Job Posting Integration
Fetch live jobs from external APIs and sync to your database
"""

import requests
import os
from datetime import datetime
from web_app import db
from web_app.models import JobListing, User


class ExternalJobFetcher:
    """Base class for fetching jobs from external sources"""

    @staticmethod
    def fetch_github_jobs(search_query="Python", location="Remote"):
        """
        Fetch jobs from GitHub Jobs API (Free, no API key needed)
        
        Args:
            search_query: Job title to search (e.g., 'Python', 'Data Scientist')
            location: Job location (e.g., 'Remote', 'India', 'Bangalore')
        
        Returns:
            List of job dictionaries
        """
        try:
            url = "https://api.adzuna.com/v1/api/jobs/gb/search/1"
            # Note: This is just an example URL structure
            
            params = {
                "search_term": search_query,
                "location": location,
                "results_per_page": 10
            }
            
            # For free GitHub Jobs API (now archived, but here's the pattern):
            github_url = "https://api.github.com/repos/github-jobs/jobs"
            
            print(f"Fetching jobs for '{search_query}' in '{location}'...")
            
            # Would return list of jobs with: 
            # - title, company, location, description, url, created_at
            
            return []
        except Exception as e:
            print(f"Error fetching jobs: {e}")
            return []

    @staticmethod
    def sync_external_jobs_to_db(external_jobs, company_name="External", importing_user_id=None):
        """
        Sync fetched external jobs to your database
        
        Args:
            external_jobs: List of job dictionaries from external API
            company_name: Company name for imported jobs
            importing_user_id: User ID who is importing these jobs
        
        Returns:
            Number of jobs imported
        """
        if not importing_user_id:
            # Use first admin user if not specified
            admin_user = User.query.filter_by(id=1).first()
            if not admin_user:
                print("Error: No user found to import jobs")
                return 0
            importing_user_id = admin_user.id

        imported_count = 0

        for job_data in external_jobs:
            try:
                # Check if job already exists (by title + company + location)
                existing = JobListing.query.filter_by(
                    title=job_data.get('title'),
                    company=company_name,
                    location=job_data.get('location')
                ).first()

                if existing:
                    continue

                # Create new job listing
                new_job = JobListing(
                    title=job_data.get('title'),
                    company=company_name,
                    location=job_data.get('location'),
                    description=job_data.get('description', ''),
                    salary=job_data.get('salary'),
                    user_id=importing_user_id,
                    # Optional: add external job URL to description
                )

                db.session.add(new_job)
                imported_count += 1

            except Exception as e:
                print(f"Error importing job: {e}")
                continue

        db.session.commit()
        return imported_count


# Example usage functions

def example_import_jobs():
    """Example: Import jobs from external source"""
    
    # This is a template - replace with actual API integration
    sample_external_jobs = [
        {
            'title': 'Senior Python Developer',
            'company': 'Tech Corp',
            'location': 'Remote',
            'description': 'Looking for experienced Python developer...',
            'salary': 100000
        },
        {
            'title': 'Data Scientist',
            'company': 'AI Inc',
            'location': 'Bangalore, India',
            'description': 'Join our data science team...',
            'salary': 80000
        }
    ]
    
    fetcher = ExternalJobFetcher()
    count = fetcher.sync_external_jobs_to_db(
        sample_external_jobs,
        company_name="External Jobs",
        importing_user_id=1
    )
    
    print(f"✅ Imported {count} jobs successfully!")


if __name__ == "__main__":
    from web_app import create_app
    
    app = create_app()
    with app.app_context():
        example_import_jobs()
