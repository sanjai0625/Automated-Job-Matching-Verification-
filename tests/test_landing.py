from web_app import db, bcrypt
from web_app.models import Company
from web_app.models import User


def test_root_shows_random_company(client, app):
    # create two companies
    c1 = Company(name='Alpha Inc', description='Alpha company')
    c2 = Company(name='Beta LLC', description='Beta company')
    db.session.add_all([c1, c2])
    db.session.commit()

    resp = client.get('/')
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    # Should contain one of the company names and both CTA buttons
    assert ('Alpha Inc' in body) or ('Beta LLC' in body)
    assert 'Post a Job' in body
    assert 'Write a Review' in body


def test_landing_shows_sentiment_rating(client, app):
    # When companies exist, landing should show sentiment rating label
    # seed one company + review
    from web_app.models import Company, Review
    c = Company(name='SentTest', description='S')
    db.session.add(c)
    db.session.commit()
    r = Review(company_id=c.id, rating=4, sentiment_score=0.9, job_title='X', pros='Good', cons='')
    db.session.add(r)
    db.session.commit()

    resp = client.get('/')
    assert resp.status_code == 200
    assert 'Sentiment rating' in resp.get_data(as_text=True)


def test_post_prefill_when_logged_in(client, app):
    # create company and user
    comp = Company(name='Gamma Co', description='Gamma')
    db.session.add(comp)
    user = User(email='p@user.example')
    user.set_password('pw', bcrypt)
    db.session.add(user)
    db.session.commit()

    # login
    client.post('/login', data={'email': user.email, 'password': 'pw'}, follow_redirects=True)

    # GET /post should prefill the company field when ?company= provided
    resp = client.get(f'/post?company={comp.name}')
    assert resp.status_code == 200
    text = resp.get_data(as_text=True)
    # company field should contain company name
    assert f'value="{comp.name}"' in text or comp.name in text


def test_landing_links_have_write_anchor(client, app):
    c = Company(name='Delta', description='D')
    db.session.add(c)
    db.session.commit()

    r = client.get('/')
    assert r.status_code == 200
    t = r.get_data(as_text=True)
    # landing should link to company detail with #write-review anchor
    assert f"/company/{c.id}#write-review" in t
