from web_app import db, bcrypt
from web_app.models import User, JobListing


def login(client, email='owner@example.com', password='pass1234'):
    return client.post('/login', data={'email': email, 'password': password}, follow_redirects=True)


def test_post_edit_delete_job(client, app):
    # create a user directly
    user = User(email='owner@example.com')
    user.set_password('pass1234', bcrypt)
    db.session.add(user)
    db.session.commit()

    # login
    resp = login(client)
    assert resp.status_code in (200, 302)

    # post a new job
    resp = client.post('/post', data={
        'title': 'New Job',
        'company': 'ExampleCo',
        'location': 'Remote',
        'salary': '100000',
        'description': 'Exciting role',
    }, follow_redirects=True)
    assert b'Job listing posted successfully' in resp.data

    job = JobListing.query.filter_by(title='New Job').first()
    assert job is not None

    # edit job
    resp = client.post(f'/job/{job.id}/edit', data={
        'title': 'Updated Job',
        'company': 'ExampleCo',
        'location': 'Remote',
        'salary': '120000',
        'description': 'Even more exciting',
    }, follow_redirects=True)
    assert b'Job updated successfully' in resp.data

    job = JobListing.query.get(job.id)
    assert job.title == 'Updated Job'

    # delete job
    resp = client.post(f'/job/{job.id}/delete', follow_redirects=True)
    assert b'Job deleted' in resp.data

    job = JobListing.query.get(job.id)
    assert job is None


def test_post_requires_login(client, app):
    # unauthenticated GET and POST to /post should redirect to login
    resp = client.get('/post', follow_redirects=False)
    assert resp.status_code in (302, 401)

    # POST without login should redirect to login and not create a job
    resp = client.post('/post', data={'title': 'Should Fail', 'company': 'X', 'location': 'Y', 'description': 'z'}, follow_redirects=True)
    assert b'Login' in resp.data or b'Register' in resp.data
    assert JobListing.query.filter_by(title='Should Fail').first() is None
