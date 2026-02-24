"""Small helper to create database tables using the SQLAlchemy models.

Usage:
  Set environment variables (DATABASE_URL or DB_*) then:

    $ python -m web_app.init_db

This will call db.create_all() using the application's configuration.
"""
from . import create_app, db, bcrypt


def init_db(config_object='web_app.config.Config'):
    app = create_app(config_object)
    with app.app_context():
        db.create_all()
        print('Database tables created (if not present).')


def seed_db(config_object='web_app.config.Config'):
  """Seed the database with example companies, reviews and a job or two if empty."""
  app = create_app(config_object)
  with app.app_context():
    # Ensure tables exist
    db.create_all()

    from .models import Company, Review, User, JobListing

    if Company.query.count() == 0:
      sample = [
        {
          'name': 'TechCorp Solutions',
          'description': 'A leading provider of cutting-edge software and hardware.',
          'website': 'https://techcorp.example'
        },
        {'name': 'Global Finance Group', 'description': 'Investment banking and asset management.'},
        {'name': 'Retail Innovate Inc.', 'description': 'Fast-growing e-commerce platform.'},
        {'name': 'Clean Energy Start', 'description': 'Sustainable and renewable energy.'},
        {'name': 'Skyline Media', 'description': 'Digital advertising and content creation.'},
        {'name': 'TCS (Tata Consultancy Services)', 'description': 'Global leader in IT services and consulting.'},
        {'name': 'Wipro', 'description': 'Leading provider of IT solutions and services.'},
        {'name': 'Infosys', 'description': 'Global consulting, technology and next-generation digital services.'},
        {'name': 'HCL Technologies', 'description': 'Global technology company providing software and IT services.'},
        {'name': 'Cognizant', 'description': 'Professional services company transforming businesses.'},
        {'name': 'Accenture', 'description': 'Global professional services company.'},
        {'name': 'IBM India', 'description': 'Technology and consulting services.'},
        {'name': 'Microsoft India', 'description': 'Technology solutions and cloud services.'},
        {'name': 'Google India', 'description': 'Internet services and products.'},
        {'name': 'Amazon India', 'description': 'E-commerce and cloud computing.'},
      ]

      for c in sample:
        comp = Company(name=c['name'], description=c.get('description'), website=c.get('website'))
        db.session.add(comp)

      db.session.commit()
      print('Seeded sample companies.')

    # create a couple of users and a job and review for demo
    if User.query.count() == 0:
      u = User(email='demo.user@example.com')
      u.set_password('password', bcrypt)
      db.session.add(u)
      db.session.commit()

    if JobListing.query.count() == 0:
      poster = User.query.first()
      comp = Company.query.first()
      j = JobListing(title='Sample Engineer', company=comp.name if comp else 'Acme', location='Remote', description='This is a seeded sample job.', salary=90000, user_id=poster.id)
      db.session.add(j)
      db.session.commit()
      print('Seeded sample job.')

    # Add sample reviews for every company (use sentiment analyzer to set sentiment_score)
    if Review.query.count() == 0:
      from .sentiment_module import analyze_sentiment
      reviewer = User.query.first()
      sample_reviews = [
        (5, 'Software Engineer', 'Great team with supportive management', 'Long hours sometimes'),
        (4, 'Product Manager', 'Clear roadmap, good leadership', 'Tight deadlines occasionally'),
        (2, 'Support Rep', 'Friendly teammates', 'Low pay and long shifts'),
        (3, 'Sales', 'Decent benefits', 'High pressure sales targets'),
        (5, 'Data Scientist', 'Excellent mentorship and resources', 'Rarely any downsides')
      ]

      companies = Company.query.all()
      import random
      # create a small set of reviews per company to make sentiment averages more representative
      for comp in companies:
        n_reviews = random.randint(2, 5)
        for j in range(n_reviews):
          rating, job_title, pros, cons = random.choice(sample_reviews)
          # slightly vary text for more realistic seeds
          pros_v = pros + ('' if j == 0 else f' (review {j+1})')
          cons_v = cons
          text_blob = ' '.join([job_title or '', pros_v or '', cons_v or ''])
          sentiment = analyze_sentiment(text_blob)
          r = Review(company_id=comp.id, user_id=(reviewer.id if reviewer else None), rating=rating, job_title=job_title, pros=pros_v, cons=cons_v, sentiment_score=sentiment.get('score') if sentiment else None)
          db.session.add(r)

      db.session.commit()
      print('Seeded sample reviews for all companies.')


if __name__ == '__main__':
    # simple CLI: if 'seed' passed as argument, seed the DB after creating tables
    import sys

    init_db()
    if len(sys.argv) > 1 and sys.argv[1] == 'seed':
        seed_db()
