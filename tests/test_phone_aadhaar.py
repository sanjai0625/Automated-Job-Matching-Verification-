from web_app import db, bcrypt
from web_app.models import User
import re


def test_phone_and_aadhaar_match_flow(client, app):
    u = User(email='pverify@example.com')
    u.set_password('pw', bcrypt)
    db.session.add(u)
    db.session.commit()

    # login
    client.post('/login', data={'email': u.email, 'password': 'pw'}, follow_redirects=True)

    # send otp for a phone that will mock-match Aadhaar (endswith 000)
    resp = client.post('/account/send-otp', data={'phone': '919999000'}, follow_redirects=True)
    text = resp.get_data(as_text=True)
    m = re.search(r'OTP generated for demo:\s*(\d{3})', text)
    assert m, 'OTP not returned in response in demo mode'
    otp = m.group(1)

    # confirm otp
    resp = client.post('/account/confirm-otp', data={'otp': otp}, follow_redirects=True)
    assert b'Phone successfully verified' in resp.data

    user = User.query.filter_by(email=u.email).first()
    assert user.phone_verified is True

    # verify against Aadhaar (mock) -> phone endswith 000 so mock returns match
    resp = client.post('/account/verify-aadhaar', follow_redirects=True)
    assert b'Phone confirmed against Aadhaar' in resp.data

    user = User.query.filter_by(email=u.email).first()
    assert user.aadhaar_phone_verified is True


def test_phone_and_aadhaar_no_match(client, app):
    u = User(email='nomatch@example.com')
    u.set_password('pw', bcrypt)
    db.session.add(u)
    db.session.commit()

    client.post('/login', data={'email': u.email, 'password': 'pw'}, follow_redirects=True)

    # send otp for a phone NOT matching
    resp = client.post('/account/send-otp', data={'phone': '919998888'}, follow_redirects=True)
    text = resp.get_data(as_text=True)
    import re
    m = re.search(r'OTP generated for demo:\s*(\d{3})', text)
    otp = m.group(1)
    resp = client.post('/account/confirm-otp', data={'otp': otp}, follow_redirects=True)
    assert b'Phone successfully verified' in resp.data

    # verify against Aadhaar (mock) -> will NOT match
    resp = client.post('/account/verify-aadhaar', follow_redirects=True)
    assert b'did NOT match' or b'did NOT match' in resp.get_data(as_text=True)
    user = User.query.filter_by(email=u.email).first()
    assert user.aadhaar_phone_verified is False
