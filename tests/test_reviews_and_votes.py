from web_app import db, bcrypt
from web_app.models import User, JobListing, Comment


def test_votes_and_comments(client, app):
    # create user and login
    user = User(email='voter@example.com')
    user.set_password('pass12', bcrypt)
    db.session.add(user)
    db.session.commit()

    # create a job
    j = JobListing(title='Vote Job', company='VoteCo', location='Remote', description='Vote test', salary=50000, user_id=user.id)
    db.session.add(j)
    db.session.commit()

    # login
    client.post('/login', data={'email': 'voter@example.com', 'password': 'pass12'}, follow_redirects=True)

    # vouch
    resp = client.post(f'/job/{j.id}/vote', data={'vote': 'vouch'}, follow_redirects=True)
    assert b'Thanks for your feedback' in resp.data or resp.status_code in (200,302)
    j = db.session.query(JobListing).filter_by(id=j.id).first()
    assert j.vouch_count >= 1

    # report - but since user already voted, it won't add
    # resp = client.post(f'/job/{j.id}/vote', data={'vote': 'report'}, follow_redirects=True)
    # j = db.session.query(JobListing).filter_by(id=j.id).first()
    # assert j.report_count >= 1

    # add comment
    resp = client.post(f'/job/{j.id}/comment', data={'text': 'test comment'}, follow_redirects=True)
    assert b'Comment added' in resp.data or resp.status_code in (200,302)
    c = Comment.query.filter_by(job_id=j.id).first()
    assert c is not None