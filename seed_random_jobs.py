"""
seed_random_jobs.py
-------------------
Populates the database with realistic, professional job postings spread
across all companies.

  - 60% get a FUTURE deadline  → show as active with countdown
  - 40% get a PAST deadline    → appear in "Old Job Postings"

Usage:
    python seed_random_jobs.py
"""

import random
import sys
import time
from datetime import datetime, timedelta

print("⏳ Starting... (loading Flask app, please wait 5-10 seconds)")
sys.stdout.flush()

from web_app import create_app, db
from web_app.models import Company, JobListing, User

print("✅ Flask app loaded! Connecting to database...")
sys.stdout.flush()

# ── Professional job data pool ────────────────────────────────────────────────

JOB_TITLES = [
    "Senior Software Engineer",
    "Full Stack Developer",
    "Data Scientist",
    "Product Manager",
    "UX/UI Designer",
    "DevOps Engineer",
    "Cloud Architect",
    "Machine Learning Engineer",
    "Backend Developer",
    "Frontend Developer",
    "Mobile App Developer (Android)",
    "Mobile App Developer (iOS)",
    "Cybersecurity Analyst",
    "Business Analyst",
    "QA Engineer",
    "Scrum Master / Agile Coach",
    "Technical Lead",
    "Database Administrator",
    "Marketing Manager",
    "Human Resources Business Partner",
    "Financial Analyst",
    "Operations Manager",
    "Customer Success Manager",
    "Sales Executive",
    "Content Strategist",
    "Network Engineer",
    "Embedded Systems Engineer",
    "AI Research Scientist",
    "Site Reliability Engineer (SRE)",
    "Technical Program Manager",
]

LOCATIONS = [
    "Bangalore, Karnataka",
    "Mumbai, Maharashtra",
    "Hyderabad, Telangana",
    "Chennai, Tamil Nadu",
    "Pune, Maharashtra",
    "Delhi NCR",
    "Kolkata, West Bengal",
    "Ahmedabad, Gujarat",
    "Remote (India)",
    "Noida, Uttar Pradesh",
    "Gurgaon, Haryana",
    "Kochi, Kerala",
]

SALARY_RANGES = [
    "₹4,00,000 – ₹7,00,000 per annum",
    "₹7,00,000 – ₹12,00,000 per annum",
    "₹12,00,000 – ₹18,00,000 per annum",
    "₹18,00,000 – ₹25,00,000 per annum",
    "₹25,00,000 – ₹40,00,000 per annum",
    "₹40,00,000 – ₹60,00,000 per annum",
    "Competitive (based on experience)",
    None,  # some listings don't show salary
]

DESCRIPTIONS = [
    (
        "We are looking for a highly motivated professional to join our growing team. "
        "You will work closely with cross-functional teams to design, develop, and deliver "
        "high-quality solutions. Strong communication skills and a passion for innovation are essential. "
        "Experience with Agile methodologies is preferred. We offer a collaborative work environment, "
        "flexible hours, and excellent growth opportunities."
    ),
    (
        "This is an exciting opportunity to be part of a fast-paced, dynamic organization. "
        "The ideal candidate will have hands-on experience in the relevant domain, a strong "
        "analytical mindset, and the ability to work independently as well as in a team. "
        "You will be responsible for end-to-end ownership of your projects and deliverables. "
        "Competitive compensation and benefits package offered."
    ),
    (
        "Join our world-class engineering team and help build products used by millions. "
        "You will tackle complex technical challenges, mentor junior team members, and "
        "contribute to architectural decisions. We value curiosity, ownership, and a bias "
        "for action. Prior experience in a startup or product company is a plus. "
        "Hybrid/remote work options available."
    ),
    (
        "We are seeking a talented individual with a proven track record to drive key "
        "initiatives across our business. You will collaborate with stakeholders at all "
        "levels, translate business requirements into actionable plans, and ensure timely "
        "delivery. Strong problem-solving skills and attention to detail are a must. "
        "Health insurance, PF, and performance bonuses included."
    ),
    (
        "As part of our expansion, we are hiring for this critical role. You will be "
        "responsible for delivering impactful results in a fast-growing environment. "
        "The role demands technical expertise, leadership qualities, and a customer-first "
        "mindset. We invest heavily in employee development and offer clear career progression paths. "
        "Apply now and be part of something great!"
    ),
    (
        "We are building the next generation of digital products and need passionate "
        "professionals to join us. You will work in a collaborative, inclusive environment "
        "where your ideas are valued. The role involves working with cutting-edge technologies "
        "and solving real-world problems at scale. Excellent work-life balance, learning budget, "
        "and stock options for senior roles."
    ),
]

# ── Main seeding logic ────────────────────────────────────────────────────────

app = create_app()

with app.app_context():
    companies = Company.query.all()
    if not companies:
        print("❌ No companies found in the database. Please add companies first.")
        sys.exit(1)

    # We need at least one user to be the poster (use the first user, or create a system one)
    poster = User.query.first()
    if not poster:
        print("❌ No users found. Please register at least one user first.")
        sys.exit(1)

    now = datetime.utcnow()
    total = 30
    created = 0

    print(f"🏢 Found {len(companies)} companies.")
    print(f"👤 Using '{poster.email}' as the job poster.")
    print(f"📝 Generating {total} professional job postings...\n")

    used_combos = set()  # avoid exact duplicate (company, title) pairs

    for i in range(1, total + 1):
        # Pick a random company and title (avoid exact duplicates)
        attempts = 0
        while True:
            company = random.choice(companies)
            title = random.choice(JOB_TITLES)
            combo = (company.id, title)
            if combo not in used_combos or attempts > 50:
                used_combos.add(combo)
                break
            attempts += 1

        location = random.choice(LOCATIONS)
        salary_str = random.choice(SALARY_RANGES)
        description = random.choice(DESCRIPTIONS)

        # 60% future deadline (active), 40% past (expired)
        if random.random() < 0.60:
            days_ahead = random.randint(3, 45)
            deadline = now + timedelta(days=days_ahead)
            status = "ACTIVE  "
        else:
            days_ago = random.randint(2, 90)
            deadline = now - timedelta(days=days_ago)
            status = "EXPIRED "

        listing = JobListing(
            title=title,
            company=company.name,
            location=location,
            salary=None,  # stored as Numeric; we embed salary in description instead
            description=f"{description}\n\n💰 Salary: {salary_str}" if salary_str else description,
            user_id=poster.id,
            deadline=deadline,
        )
        db.session.add(listing)
        created += 1

        # Progress bar
        percent = int((i / total) * 100)
        bar_len = 30
        filled = int(bar_len * i / total)
        bar = "█" * filled + "░" * (bar_len - filled)
        sys.stdout.write(
            f"\r  [{bar}] {percent:3d}%  ({i}/{total})  {status} → {company.name[:20]!r}: '{title[:28]}'"
        )
        sys.stdout.flush()
        time.sleep(0.04)

    db.session.commit()

    active_count = JobListing.query.filter(JobListing.deadline >= now).count()
    expired_count = JobListing.query.filter(JobListing.deadline < now).count()
    no_deadline_count = JobListing.query.filter(JobListing.deadline == None).count()

    print(f"\n\n✅ Done! Created {created} new job listing(s).")
    print(f"\n📊 Database totals:")
    print(f"   🟢 Active  (future deadline) : {active_count}")
    print(f"   🔴 Expired (past deadline)   : {expired_count}")
    print(f"   ⚪ No deadline set           : {no_deadline_count}")
    print("\n👉 Visit any company page to see the new job postings with countdown timers!")
    print("   The 'Old Job Postings' button in the nav will show expired ones.\n")
