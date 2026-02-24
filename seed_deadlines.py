"""
Run once to seed random deadlines on all existing job postings.
  - ~60% get a FUTURE deadline  → show as active with countdown
  - ~40% get a PAST deadline    → show as "Old Job Postings"

Usage:
    python seed_deadlines.py
"""
import random
import sys
import time
from datetime import datetime, timedelta

from web_app import create_app, db
from web_app.models import JobListing

app = create_app()

with app.app_context():
    jobs = JobListing.query.all()
    total = len(jobs)

    if not jobs:
        print("No job listings found in the database.")
        sys.exit(0)

    print(f"Found {total} job listing(s). Assigning random deadlines...\n")

    now = datetime.utcnow()

    for i, job in enumerate(jobs, start=1):
        roll = random.random()
        if roll < 0.60:
            days_ahead = random.randint(1, 30)
            job.deadline = now + timedelta(days=days_ahead)
            status = "ACTIVE  "
        else:
            days_ago = random.randint(1, 60)
            job.deadline = now - timedelta(days=days_ago)
            status = "EXPIRED "

        # Progress bar
        percent = int((i / total) * 100)
        bar_len = 30
        filled = int(bar_len * i / total)
        bar = "█" * filled + "░" * (bar_len - filled)
        sys.stdout.write(
            f"\r  [{bar}] {percent:3d}%  ({i}/{total})  {status} → '{job.title[:30]}'"
        )
        sys.stdout.flush()
        time.sleep(0.05)  # Sleep for 50ms so the user can see the progress bar

    db.session.commit()

    print(f"\n\n✅ Done! Updated {total} job listing(s).")

    active  = [j for j in jobs if j.deadline >= now]
    expired = [j for j in jobs if j.deadline <  now]
    print(f"   🟢 Active  (future deadline) : {len(active)}")
    print(f"   🔴 Expired (past deadline)   : {len(expired)}")
    print("\n👉 Refresh any company page to see countdown timers and 'Old Job Postings'!")
