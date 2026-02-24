from web_app import create_app, db
from web_app.models import Company, Review, User
from web_app.sentiment_module import analyze_sentiment
import random

app = create_app()
with app.app_context():
    # Get all companies and users
    companies = Company.query.all()
    users = User.query.all()

    if not users:
        # Create a demo user if none exist
        demo_user = User(email='demo@example.com')
        demo_user.set_password('password', db)
        db.session.add(demo_user)
        db.session.commit()
        users = [demo_user]

    # Realistic job titles
    job_titles = [
        'Software Engineer', 'Senior Developer', 'Product Manager', 'Data Analyst',
        'System Administrator', 'DevOps Engineer', 'QA Tester', 'Technical Lead',
        'Business Analyst', 'Project Manager', 'UI/UX Designer', 'Database Administrator',
        'Security Engineer', 'Cloud Architect', 'Mobile Developer', 'Full Stack Developer',
        'Frontend Developer', 'Backend Developer', 'Machine Learning Engineer', 'IT Support Specialist'
    ]

    # Positive review templates
    positive_reviews = [
        (5, "Excellent work environment with great team collaboration. Management is very supportive and provides clear direction. The company culture is inclusive and values work-life balance.",
            "Sometimes the workload can be heavy during peak seasons, but it's manageable with good planning."),

        (5, "Outstanding company with amazing growth opportunities. I've learned so much here and the mentorship program is top-notch. Benefits are comprehensive and competitive.",
            "The learning curve was steep initially, but the training provided was excellent."),

        (4, "Great place to work with innovative projects and talented colleagues. The company invests heavily in employee development and provides modern tools and technologies.",
            "Meeting schedules can sometimes conflict, but overall the communication is good."),

        (4, "Solid company with good work culture. Management listens to employee feedback and implements positive changes. The compensation package is fair and includes good perks.",
            "Office space could be more modern, but it's functional and comfortable."),

        (5, "Fantastic organization that truly cares about its employees. The leadership team is approachable and the company values are aligned with employee well-being.",
            "Remote work policy could be more flexible, but it's still better than most companies."),

        (4, "Very professional environment with clear career progression paths. The training programs are comprehensive and the team is highly skilled.",
            "Some departments have better resources than others, but overall it's good."),

        (5, "Exceptional company culture and values. The work is challenging but rewarding, and the company provides excellent support for personal and professional growth.",
            "The onboarding process could be smoother, but once settled in, it's great."),

        (4, "Good company with strong ethical standards. The projects are interesting and the team collaboration is excellent. Benefits include health insurance and flexible hours.",
            "Salary could be slightly higher for the experience level, but overall compensation is competitive.")
    ]

    # Negative review templates
    negative_reviews = [
        (2, "The management is disorganized and communication is poor. Projects often change direction without clear reasons, making it hard to deliver quality work.",
            "The team is talented and some colleagues are great to work with."),

        (1, "Terrible work environment with high turnover. Management doesn't listen to employee concerns and the workload is unsustainable. Many promises are made but rarely kept.",
            "The office location is convenient and some benefits are decent."),

        (2, "Company culture is toxic with favoritism and lack of transparency. Career growth opportunities are limited and performance reviews are unfair.",
            "The technology stack is modern and some projects are interesting."),

        (3, "Average company with inconsistent management. Some teams are great but others are dysfunctional. The work-life balance varies greatly by department.",
            "Salary is competitive and the company has good brand recognition."),

        (1, "Extremely poor leadership and direction. The company is in constant chaos with frequent restructuring. Employee morale is low and many good people have left.",
            "The initial training was adequate and some tools are good."),

        (2, "Micromanagement is excessive and trust is low. Decision-making is slow and bureaucratic. Innovation is stifled by rigid processes.",
            "The benefits package includes some good perks and the location is convenient."),

        (3, "Company has potential but execution is poor. Management talks about change but little actually improves. The culture is outdated and resistant to new ideas.",
            "Some colleagues are excellent and the industry reputation is strong."),

        (2, "Work environment is stressful with unrealistic deadlines. Burnout is common and work-life balance is poor. Management prioritizes metrics over employee well-being.",
            "The learning opportunities exist if you can find time for them, and some projects are challenging.")
    ]

    # Combine all review templates
    all_reviews = positive_reviews + negative_reviews

    added_reviews = 0

    for company in companies:
        # Skip if company already has reviews
        existing_reviews = Review.query.filter_by(company_id=company.id).count()
        if existing_reviews > 0:
            continue

        # Generate 3-6 reviews per company
        num_reviews = random.randint(3, 6)

        for _ in range(num_reviews):
            # Select random review template
            rating, pros, cons = random.choice(all_reviews)

            # Select random job title
            job_title = random.choice(job_titles)

            # Select random user (or None for anonymous)
            reviewer = random.choice(users) if random.random() > 0.3 else None  # 70% chance of logged-in user

            # Analyze sentiment
            text_blob = f"{job_title} {pros} {cons}"
            sentiment = analyze_sentiment(text_blob)

            # Create review
            review = Review(
                company_id=company.id,
                user_id=reviewer.id if reviewer else None,
                rating=rating,
                job_title=job_title,
                pros=pros,
                cons=cons,
                sentiment_score=sentiment.get('score') if sentiment else None
            )

            db.session.add(review)
            added_reviews += 1

    if added_reviews > 0:
        db.session.commit()
        print(f"Successfully added {added_reviews} realistic reviews across {len(companies)} companies!")
        print("Reviews include both positive and negative feedback with human-like language.")
    else:
        print("No new reviews needed - companies already have reviews.")