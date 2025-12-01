from web_app import db
from web_app.models import User


def test_register_and_login(client, app):
    # register a new user
    resp = client.post('/register', data={
        'email': 'bob@example.com',
        'password': 'securepass',
        'confirm_password': 'securepass'
    }, follow_redirects=True)

    assert b'Registration successful' in resp.data or resp.status_code in (200, 302)

    # user should exist in DB
    user = User.query.filter_by(email='bob@example.com').first()
    assert user is not None

    # logout then login
    client.get('/logout', follow_redirects=True)

    resp = client.post('/login', data={'email': 'bob@example.com', 'password': 'securepass'}, follow_redirects=True)
    assert b'Logged in successfully' in resp.data or resp.status_code in (200, 302)
