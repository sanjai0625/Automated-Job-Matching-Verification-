from web_app import db, bcrypt
from web_app.models import User, JobListing


def test_user_and_job_creation(app):
    # create a user and a job in the test DB
    user = User(email='alice@example.com')
    user.set_password('password123', bcrypt)
    db.session.add(user)
    db.session.commit()

    assert user.id is not None

    job = JobListing(title='Test Job', company='ACME', location='Remote', description='Great job', salary=50000, user_id=user.id)
    db.session.add(job)
    db.session.commit()

    assert job.id is not None
    assert job.poster.email == 'alice@example.com'
