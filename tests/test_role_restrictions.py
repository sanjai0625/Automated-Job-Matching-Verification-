from web_app import db, bcrypt
from web_app.models import User, Company, JobListing, Review


def test_user_cannot_post_job_after_review(client, app):
    # create user and company and a review
    user = User(email='review_then_job@example.com')
    user.set_password('pw', bcrypt)
    db.session.add(user)
    comp = Company(name='RjCo', description='role test')
    db.session.add(comp)
    db.session.commit()

    # make a review by user
    r = Review(company_id=comp.id, user_id=user.id, rating=4, job_title='Tester', pros='Good', cons='')
    db.session.add(r)
    db.session.commit()

    # login and attempt to post a job
    client.post('/login', data={'email': user.email, 'password': 'pw'}, follow_redirects=True)
    resp = client.post('/post', data={'title': 'Should be blocked', 'company': 'RjCo', 'location': 'Remote', 'description': 'x'*20, 'salary': ''}, follow_redirects=True)
    assert b'Accounts that post reviews cannot create job listings' in resp.data
    assert JobListing.query.filter_by(title='Should be blocked').first() is None


def test_user_cannot_post_review_after_job(client, app):
    # create user and company and a job
    user = User(email='job_then_review@example.com')
    user.set_password('pw2', bcrypt)
    db.session.add(user)
    comp = Company(name='JrCo', description='role test 2')
    db.session.add(comp)
    db.session.commit()

    # create a job posted by the user
    j = JobListing(title='MyJob', company=comp.name, location='Anywhere', description='desc', salary=1000, user_id=user.id)
    db.session.add(j)
    db.session.commit()

    # login and attempt to post review
    client.post('/login', data={'email': user.email, 'password': 'pw2'}, follow_redirects=True)
    resp = client.post(f'/company/{comp.id}', data={'rating': '5', 'job_title': 'Dev', 'pros': 'Great', 'cons': 'None'}, follow_redirects=True)
    assert b'Accounts that post jobs cannot post reviews' in resp.data
    assert Review.query.filter_by(company_id=comp.id, user_id=user.id).count() == 0
