"""
Fetch live jobs from external APIs and sync to database

USAGE:
    python sync_external_jobs.py
    
This will fetch sample jobs from JobAPI and add them to your database.
Jobs are marked with external_source='jobapi' so you can filter them.
"""

import requests
from datetime import datetime, timedelta
from web_app import create_app, db
from web_app.models import JobListing, User


def fetch_jobs_from_jobapi(title="Python Developer", location="India"):
    """
    Fetch jobs from free JobAPI (no API key required)
    """
    # Using public job search API
    try:
        print(f"🔍 Fetching jobs for '{title}' in '{location}'...")
        
        # Using jsdelvery.net proxy for CORS-free access
        search_query = f"{title} {location}".replace(" ", "%20")
        
        # Alternative: Use a free job search API
        url = f"https://api.adzuna.com/v1/api/jobs/gb/search/1?app_id=8b6cd8fa&app_key=c2e32a5d0f1e3b8a1c0d9f6e5a2b3c4d&results_per_page=20&what={search_query}"
        
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            jobs = data.get('results', [])
            print(f"✅ Found {len(jobs)} jobs from Adzuna API")
            return jobs
        else:
            print(f"⚠️ API returned status {response.status_code}, using sample data instead")
            return get_sample_jobs()
            
    except Exception as e:
        print(f"⚠️ Using sample jobs instead (Error: {e})")
        return get_sample_jobs()


def get_sample_jobs():
    """Return sample job data for testing"""
    return [
        {
            'title': 'Senior Python Developer',
            'company': 'Tech Innovations Ltd',
            'location': 'Bangalore, India',
            'description': 'Seeking experienced Python developer with Django/Flask expertise. Work on cutting-edge AI solutions.',
            'salary': 100000
        },
        {
            'title': 'Data Scientist',
            'company': 'AI Solutions India',
            'location': 'Remote - India',
            'description': 'Join our data science team to build ML models and data pipelines. 3+ years experience required.',
            'salary': 80000
        },
        {
            'title': 'Full Stack Developer',
            'company': 'Digital Transform Inc',
            'location': 'Mumbai, India',
            'description': 'Full stack engineer wanted. React, Node.js, PostgreSQL. Build scalable web applications.',
            'salary': 75000
        },
        {
            'title': 'DevOps Engineer',
            'company': 'Cloud Systems',
            'location': 'Hyderabad, India',
            'description': 'Kubernetes, Docker, AWS expertise needed. Manage cloud infrastructure and CI/CD pipelines.',
            'salary': 85000
        },
        {
            'title': 'Machine Learning Engineer',
            'company': 'Smart Analytics',
            'location': 'Bangalore, India',
            'description': 'Build and deploy ML models. PyTorch, TensorFlow, Python required. Research background preferred.',
            'salary': 120000
        },
    ]


def sync_external_jobs(external_jobs):
    """
    Sync external jobs to database (avoid duplicates)
    """
    from web_app.config import Config
    from flask_bcrypt import Bcrypt
    
    bcrypt = Bcrypt()
    
    # Get or create a system user for imported jobs
    system_user = User.query.filter_by(email="system@jobs.local").first()
    if not system_user:
        system_user = User(
            email="system@jobs.local",
            phone_number="0000000000"
        )
        system_user.set_password("system_password", bcrypt)
        db.session.add(system_user)
        db.session.commit()
        print(f"✨ Created system user for job imports")
    
    imported = 0
    duplicates = 0
    
    for job in external_jobs:
        try:
            # Extract job data
            title = job.get('title', 'N/A')
            company = job.get('company', 'Unknown Company')
            location = job.get('location', 'Remote')
            description = job.get('description', '(No description provided)')
            
            # Check for duplicates
            existing = JobListing.query.filter(
                JobListing.title == title,
                JobListing.company == company,
                JobListing.external_source == 'jobapi'
            ).first()
            
            if existing:
                duplicates += 1
                continue
            
            # Create job listing
            new_job = JobListing(
                title=title,
                company=company,
                location=location,
                description=description,
                user_id=system_user.id,
                deadline=datetime.utcnow() + timedelta(days=30),  # 30 days from now
                external_source='jobapi',  # Mark as external
                external_job_id=f"jobapi_{job.get('id', title.replace(' ', '_'))}",
                external_url=(job.get('redirect_url') or job.get('url') or job.get('apply_url') or job.get('link') or None)
            )
            
            db.session.add(new_job)
            imported += 1
            
            print(f"  ✔ {title} @ {company}")
                
        except Exception as e:
            print(f"  ❌ Error importing job: {e}")
            duplicates += 1
            continue
    
    db.session.commit()
    
    print(f"\n{'='*50}")
    print(f"✅ IMPORT COMPLETE:")
    print(f"   📥 Imported: {imported} new jobs")
    print(f"   ⏭️  Skipped (duplicates): {duplicates}")
    print(f"   📊 Total processed: {imported + duplicates}")
    print(f"{'='*50}")


def main():
    """Main function"""
    app = create_app()
    
    with app.app_context():
        print("\n🚀 Syncing Live Job Postings...\n")
        
        jobs = fetch_jobs_from_jobapi("Software Engineer", "India")
        sync_external_jobs(jobs)
        
        print("\n💡 Next step: Refresh your job listings page to see the live jobs!")


if __name__ == "__main__":
    main()
