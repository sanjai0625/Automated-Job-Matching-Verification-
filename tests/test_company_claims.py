from web_app import db, bcrypt
from web_app.models import User, Company
from io import BytesIO


def test_claim_and_verify_flow(client, app):
    # create a user and company
    user = User(email='claimuser@example.com')
    user.set_password('pw', bcrypt)
    db.session.add(user)
    comp = Company(name='ClaimCo', description='Claim flow test')
    db.session.add(comp)
    db.session.commit()

    # login
    client.post('/login', data={'email': user.email, 'password': 'pw'}, follow_redirects=True)

    # request claim
    resp = client.post(f'/company/{comp.id}/claim', follow_redirects=True)
    assert resp.status_code == 200

    comp = Company.query.get(comp.id)
    assert comp.claim_token is not None
    assert comp.claim_requested_by_id == user.id

    # verify using token
    token = comp.claim_token
    resp = client.get(f'/company/{comp.id}/claim/verify?token={token}', follow_redirects=True)
    assert resp.status_code == 200

    comp = Company.query.get(comp.id)
    assert comp.owner_id == user.id
    assert comp.is_verified is True
    assert comp.claim_token is None


def test_logo_upload_and_permissions(client, app, tmp_path):
    # create owner and non-owner
    owner = User(email='owner2@example.com')
    owner.set_password('pw', bcrypt)
    other = User(email='other@example.com')
    other.set_password('pw2', bcrypt)
    db.session.add_all([owner, other])
    comp = Company(name='LogoCo', description='Logo test')
    db.session.add(comp)
    db.session.commit()

    # set owner_id
    comp.owner_id = owner.id
    db.session.commit()

    # owner logs in and uploads a logo file
    client.post('/login', data={'email': owner.email, 'password': 'pw'}, follow_redirects=True)
    data = {'logo': (BytesIO(b'PNGDATA'), 'logo.png')}
    resp = client.post(f'/company/{comp.id}/logo', data=data, follow_redirects=True, content_type='multipart/form-data')
    assert resp.status_code == 200
    comp = Company.query.get(comp.id)
    assert comp.logo_url is not None

    # non-owner tries to upload
    client.get('/logout', follow_redirects=True)
    client.post('/login', data={'email': other.email, 'password': 'pw2'}, follow_redirects=True)
    data = {'logo': (BytesIO(b'PNGDATA2'), 'logo2.png')}
    resp = client.post(f'/company/{comp.id}/logo', data=data, follow_redirects=True, content_type='multipart/form-data')
    assert b'Only the company owner can upload a logo' in resp.data
