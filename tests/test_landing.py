from web_app import db, bcrypt
from web_app.models import Company
from web_app.models import User


def test_root_shows_companies_list(client, app):
    # create two companies
    c1 = Company(name='Alpha Inc', description='Alpha company')
    c2 = Company(name='Beta LLC', description='Beta company')
    db.session.add_all([c1, c2])
    db.session.commit()

    resp = client.get('/')
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    # Should contain both company names
    assert 'Alpha Inc' in body
    assert 'Beta LLC' in body
    assert 'Companies' in body


def test_company_detail_shows_sentiment_rating(client, app):
    # When companies exist, company detail should show sentiment rating label
    # seed one company + review
    from web_app.models import Company, Review
    c = Company(name='SentTest', description='S')
    db.session.add(c)
    db.session.commit()
    r = Review(company_id=c.id, rating=4, sentiment_score=0.9, job_title='X', pros='Good', cons='')
    db.session.add(r)
    db.session.commit()

    resp = client.get(f'/company/{c.id}')
    assert resp.status_code == 200
    assert 'Sentiment Rating' in resp.get_data(as_text=True)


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


def test_companies_list_links_to_company_detail(client, app):
    c = Company(name='Delta', description='D')
    db.session.add(c)
    db.session.commit()

    r = client.get('/')
    assert r.status_code == 200
    t = r.get_data(as_text=True)
    # companies list should link to company detail
    assert f"/company/{c.id}" in t
