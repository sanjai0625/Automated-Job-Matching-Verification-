from web_app import create_app, db
from web_app.models import Company, Review, User
from web_app.sentiment_module import analyze_sentiment
import random

app = create_app()
with app.app_context():
    # Get all companies
    companies = Company.query.all()
    users = User.query.all()

    if not users:
        demo_user = User(email='demo@example.com')
        demo_user.set_password('password', db)
        db.session.add(demo_user)
        db.session.commit()
        users = [demo_user]

    # Diverse job titles for career progression testing
    diverse_reviews = [
        # Junior level reviews
        {
            'job_title': 'Junior Software Engineer',
            'rating': 4,
            'pros': 'Great learning environment with supportive mentors. Good work-life balance for entry level.',
            'cons': 'Sometimes feel overwhelmed with complex tasks, but team helps out.',
            'sentiment': 0.3
        },
        {
            'job_title': 'Associate Developer',
            'rating': 3,
            'pros': 'Good training programs and opportunities to learn new technologies.',
            'cons': 'Workload can be heavy during crunch periods, affecting work-life balance.',
            'sentiment': 0.1
        },
        {
            'job_title': 'Entry Level Analyst',
            'rating': 4,
            'pros': 'Excellent onboarding process and team collaboration. Clear growth path outlined.',
            'cons': 'Some processes are outdated and could be more efficient.',
            'sentiment': 0.4
        },

        # Mid level reviews
        {
            'job_title': 'Software Engineer',
            'rating': 4,
            'pros': 'Good balance of challenging projects and professional development. Management is approachable.',
            'cons': 'Career progression could be faster with more clear milestones.',
            'sentiment': 0.2
        },
        {
            'job_title': 'Senior Analyst',
            'rating': 3,
            'pros': 'Autonomy in decision making and good technical challenges.',
            'cons': 'Limited upward mobility and compensation not competitive for experience level.',
            'sentiment': -0.1
        },
        {
            'job_title': 'Mid-Level Developer',
            'rating': 4,
            'pros': 'Strong technical culture and innovation focus. Good benefits package.',
            'cons': 'Meeting heavy culture can be draining at times.',
            'sentiment': 0.3
        },

        # Senior level reviews
        {
            'job_title': 'Senior Software Engineer',
            'rating': 4,
            'pros': 'Leadership opportunities and technical ownership. Excellent compensation and benefits.',
            'cons': 'High expectations and pressure to deliver consistently.',
            'sentiment': 0.1
        },
        {
            'job_title': 'Principal Engineer',
            'rating': 5,
            'pros': 'Complete autonomy and ability to shape technical direction. Outstanding work culture.',
            'cons': 'Very demanding role with significant responsibility.',
            'sentiment': 0.5
        },
        {
            'job_title': 'Tech Lead',
            'rating': 4,
            'pros': 'Mentoring opportunities and technical leadership. Competitive salary and perks.',
            'cons': 'Managing team dynamics can be challenging.',
            'sentiment': 0.2
        },
        {
            'job_title': 'Senior Manager',
            'rating': 3,
            'pros': 'Strategic involvement and good work-life balance at this level.',
            'cons': 'Politics and bureaucracy can be frustrating. Limited technical work.',
            'sentiment': -0.2
        }
    ]

    added_reviews = 0

    for company in companies:
        # Check existing reviews for this company
        existing_count = Review.query.filter_by(company_id=company.id).count()

        # Add diverse reviews if we have fewer than 8
        reviews_to_add = max(0, 8 - existing_count)

        if reviews_to_add > 0:
            # Select random reviews from our diverse set
            selected_reviews = random.sample(diverse_reviews, min(reviews_to_add, len(diverse_reviews)))

            for review_data in selected_reviews:
                reviewer = random.choice(users) if random.random() > 0.3 else None

                # Check for duplicates
                existing = Review.query.filter_by(
                    company_id=company.id,
                    job_title=review_data['job_title'],
                    rating=review_data['rating']
                ).first()

                if not existing:
                    review = Review(
                        company_id=company.id,
                        user_id=reviewer.id if reviewer else None,
                        rating=review_data['rating'],
                        job_title=review_data['job_title'],
                        pros=review_data['pros'],
                        cons=review_data['cons'],
                        sentiment_score=review_data['sentiment']
                    )

                    db.session.add(review)
                    added_reviews += 1

    if added_reviews > 0:
        db.session.commit()
        print(f"Successfully added {added_reviews} diverse reviews for career progression analysis!")
        print("Reviews include Junior, Mid-level, and Senior positions for better predictions.")
    else:
        print("No additional reviews needed - companies already have sufficient diverse reviews.")