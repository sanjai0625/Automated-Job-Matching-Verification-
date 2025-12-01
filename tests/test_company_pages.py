from web_app import db, bcrypt
from web_app.models import Company, Review, JobListing, User


def test_company_reviews_only_view(client, app):
    # create company and some reviews
    comp = Company(name='OnlyReviewsCo', description='Reviews only')
    db.session.add(comp)
    db.session.commit()

    r1 = Review(company_id=comp.id, rating=5, job_title='Dev', pros='Great', cons='')
    r2 = Review(company_id=comp.id, rating=2, job_title='Ops', pros='Okay', cons='Long hours')
    db.session.add_all([r1, r2])
    db.session.commit()

    resp = client.get(f'/company/{comp.id}/reviews')
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert 'Great' in body
    assert 'Long hours' in body
    # should not show job posting titles
    assert 'Job Listings' not in body


def test_company_jobs_only_view(client, app):
    # create a user and company and jobs
    u = User(email='jobposter@example.com')
    u.set_password('pw', bcrypt)
    db.session.add(u)
    comp = Company(name='JobsOnlyCo', description='Jobs only')
    db.session.add(comp)
    db.session.commit()

    j1 = JobListing(title='Backend Engineer', company=comp.name, location='Remote', description='Backend work', salary=120000, user_id=u.id)
    j2 = JobListing(title='Frontend Engineer', company=comp.name, location='SF', description='Frontend', salary=110000, user_id=u.id)
    db.session.add_all([j1, j2])
    db.session.commit()

    resp = client.get(f'/company/{comp.id}/jobs')
    assert resp.status_code == 200
    txt = resp.get_data(as_text=True)
    assert 'Backend Engineer' in txt
    assert 'Frontend Engineer' in txt
    # should not show reviews
    assert 'Pros' not in txt
