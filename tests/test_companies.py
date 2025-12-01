from web_app import db, bcrypt
from web_app.models import User, Company, Review


def test_company_and_review_flow(client, app):
    # create a user
    user = User(email='rviewer@example.com')
    user.set_password('testpass', bcrypt)
    db.session.add(user)
    db.session.commit()

    # create a company
    comp = Company(name='ExampleCo', description='An example company')
    db.session.add(comp)
    db.session.commit()

    # access companies list
    resp = client.get('/companies')
    assert resp.status_code == 200

    # access company page
    resp = client.get(f'/company/{comp.id}')
    assert resp.status_code == 200

    # need login to post review
    client.post('/login', data={'email': 'rviewer@example.com', 'password': 'testpass'}, follow_redirects=True)

    resp = client.post(f'/company/{comp.id}', data={'rating': '5', 'job_title': 'Eng', 'pros': 'Great', 'cons': 'None'}, follow_redirects=True)
    assert b'Review added' in resp.data or resp.status_code in (200,302)

    # review exists
    r = Review.query.filter_by(company_id=comp.id).first()
    assert r is not None


def test_company_sentiment_rating_computed(client, app):
    from web_app.models import Company, Review

    comp = Company(name='SentCo', description='Sentiment sample')
    db.session.add(comp)
    db.session.commit()

    # add reviews with sentiment_score values
    r1 = Review(company_id=comp.id, rating=5, sentiment_score=0.8, job_title='A', pros='Good', cons='')
    r2 = Review(company_id=comp.id, rating=3, sentiment_score=0.4, job_title='B', pros='Ok', cons='')
    db.session.add_all([r1, r2])
    db.session.commit()

    # sentiment_rating should be average of scores scaled 1-5
    # avg score = (0.8+0.4)/2 = 0.6 -> scaled = 0.6*5 = 3.0
    comp = Company.query.get(comp.id)
    assert comp.sentiment_rating == 3.0