"""Quick seed: 10 random job postings across all companies, deadlines up to 31 Mar 2026."""
import random, sys
from datetime import datetime, timedelta

from web_app import create_app, db
from web_app.models import Company, JobListing, User

TITLES = [
    "Senior Software Engineer", "Full Stack Developer", "Data Scientist",
    "Product Manager", "UX/UI Designer", "DevOps Engineer",
    "Machine Learning Engineer", "QA Engineer", "Marketing Manager",
    "Cloud Architect", "Mobile App Developer", "Cybersecurity Analyst",
]
LOCATIONS = [
    "Bangalore, Karnataka", "Mumbai, Maharashtra", "Hyderabad, Telangana",
    "Chennai, Tamil Nadu", "Remote (India)", "Delhi NCR", "Pune, Maharashtra",
]
SALARIES = [
    "₹7,00,000 – ₹12,00,000 per annum", "₹12,00,000 – ₹18,00,000 per annum",
    "₹18,00,000 – ₹25,00,000 per annum", "₹25,00,000 – ₹40,00,000 per annum",
    "Competitive (based on experience)",
]
DESC = (
    "We are looking for a motivated professional to join our growing team. "
    "You will collaborate with cross-functional teams to deliver high-quality solutions. "
    "Agile experience preferred. Excellent growth opportunities and benefits."
)

app = create_app()
with app.app_context():
    companies = Company.query.all()
    poster    = User.query.first()
    now       = datetime.utcnow()
    march_end = datetime(2026, 3, 31, 23, 59, 59)

    if not companies or not poster:
        print("❌ Need at least one company and one user."); sys.exit(1)

    for i in range(10):
        company  = random.choice(companies)
        deadline = now + timedelta(seconds=random.randint(86400, int((march_end - now).total_seconds())))
        listing  = JobListing(
            title=random.choice(TITLES),
            company=company.name,
            location=random.choice(LOCATIONS),
            salary=None,
            description=f"{DESC}\n\n💰 Salary: {random.choice(SALARIES)}",
            user_id=poster.id,
            deadline=deadline,
        )
        db.session.add(listing)
        print(f"  ✔ [{i+1}/10] '{listing.title}' @ {company.name} — deadline {deadline.strftime('%d %b %Y')}")

    db.session.commit()
    print("\n✅ 10 job postings added! Refresh any company page to see them.")
