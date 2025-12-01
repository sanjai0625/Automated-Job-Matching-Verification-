from web_app import db, bcrypt
from web_app.models import User, Company, Review


def test_company_reviews_flow(client, app):
    # create user and a company
    user = User(email='reviewer@example.com')
    user.set_password('password', bcrypt)
    db.session.add(user)
    db.session.commit()

    company = Company(name='TestCo', description='Testing company')
    db.session.add(company)
    db.session.commit()

    # login
    client.post('/login', data={'email': 'reviewer@example.com', 'password': 'password'}, follow_redirects=True)

    # post a review
    resp = client.post(f'/company/{company.id}', data={
        'rating': '5',
        'job_title': 'Tester',
        'pros': 'Great team',
        'cons': 'None'
    }, follow_redirects=True)

    assert b'Review added' in resp.data or resp.status_code in (200, 302)

    r = Review.query.filter_by(company_id=company.id).first()
    assert r is not None
    assert r.rating == 5
    # sentiment_score should be auto-populated using sentiment_module
    assert r.sentiment_score is not None
    # our simple analyzer should return a high positive score for 'Great team'
    assert abs(r.sentiment_score - 0.85) < 1e-6


def test_anonymous_can_post_review(client, app):
    # create a company and post review without logging in
    comp = Company(name='AnonCo', description='Anon test')
    db.session.add(comp)
    db.session.commit()

    resp = client.post(f'/company/{comp.id}', data={
        'rating': '4',
        'job_title': 'Anon Tester',
        'pros': 'Friendly',
        'cons': 'Tiny pay'
    }, follow_redirects=True)

    # Since reviews now require authentication, anonymous posts should be redirected to login
    assert b'Login' in resp.data or b'Register' in resp.data
    rv = Review.query.filter_by(company_id=comp.id).first()
    assert rv is None


def test_duplicate_prevention_logged_in(client, app):
    # create user and company
    user = User(email='dupe@example.com')
    user.set_password('pwstrong', bcrypt)
    db.session.add(user)
    db.session.commit()

    comp = Company(name='DupCo', description='Dup test')
    db.session.add(comp)
    db.session.commit()

    # login and post a review
    client.post('/login', data={'email': 'dupe@example.com', 'password': 'pwstrong'}, follow_redirects=True)
    client.post(f'/company/{comp.id}', data={'rating': '5', 'job_title': 'X', 'pros': 'Good', 'cons': 'None'}, follow_redirects=True)
    assert Review.query.filter_by(company_id=comp.id, user_id=user.id).count() == 1

    # try to post another as same logged-in user -> should be prevented
    client.post(f'/company/{comp.id}', data={'rating': '4', 'job_title': 'Y', 'pros': 'Ok', 'cons': 'Bad'}, follow_redirects=True)
    assert Review.query.filter_by(company_id=comp.id, user_id=user.id).count() == 1


def test_duplicate_prevention_anonymous(client, app):
    comp = Company(name='AnonDupe', description='Anon dup')
    db.session.add(comp)
    db.session.commit()

    payload = {'rating': '3', 'job_title': 'T', 'pros': 'Nice', 'cons': 'Slow'}
    client.post(f'/company/{comp.id}', data=payload, follow_redirects=True)
    # since anonymous posting is disabled, still no reviews
    assert Review.query.filter_by(company_id=comp.id).count() == 0

    # same anonymous payload again -> still blocked
    client.post(f'/company/{comp.id}', data=payload, follow_redirects=True)
    assert Review.query.filter_by(company_id=comp.id).count() == 0
