import random
import sys
import time
from datetime import datetime, timedelta
from web_app import create_app, db
from web_app.models import JobListing

def seed_missing_deadlines():
    app = create_app()
    with app.app_context():
        # Only target jobs with no deadline
        jobs = JobListing.query.filter(JobListing.deadline == None).all()
        total = len(jobs)

        if not jobs:
            print("No job listings with missing deadlines found.")
            return

        print(f"Found {total} job listing(s) with missing deadlines. Assigning random deadlines...\n")
        now = datetime.utcnow()

        for i, job in enumerate(jobs, start=1):
            roll = random.random()
            if roll < 0.60:
                # 60% Active (Future)
                days_ahead = random.randint(1, 45)
                job.deadline = now + timedelta(days=days_ahead)
                status = "ACTIVE  "
            else:
                # 40% Expired (Past)
                days_ago = random.randint(1, 90)
                job.deadline = now - timedelta(days=days_ago)
                status = "EXPIRED "

            # Simple progress log
            if total < 20 or i % 5 == 0 or i == total:
                print(f"[{i}/{total}] {status} -> Job ID: {job.id} ('{job.title[:20]}...')")

        db.session.commit()
        print(f"\n✅ Successfully updated {total} job listing(s).")

if __name__ == "__main__":
    seed_missing_deadlines()
