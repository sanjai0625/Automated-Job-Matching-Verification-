from web_app import create_app, db, bcrypt
from web_app.models import Company, Review, User

app = create_app()

with app.app_context():
    print('SQLALCHEMY_DATABASE_URI =', app.config.get('SQLALCHEMY_DATABASE_URI'))
    print('Companies total =', Company.query.count())
    for c in Company.query.limit(5):
        print(' -', c.name, 'reviews=', len(c.reviews), 'sentiment_rating=', c.sentiment_rating)

    client = app.test_client()
    r = client.get('/')
    txt = r.get_data(as_text=True)
    print('\nRoot status:', r.status_code)
    print('Contains Post a Job:', 'Post a Job' in txt)
    print('Contains Write a Review:', 'Write a Review' in txt)
    print('Contains Sentiment rating:', 'Sentiment rating' in txt)

    # anonymous review test
    comp = Company.query.first()
    print('\nTesting anonymous review on company:', comp.name)
    initial = Review.query.filter_by(company_id=comp.id).count()
    print('Initial review count:', initial)
    payload = {'rating': '4', 'job_title': 'DebugAnon', 'pros': 'Nice', 'cons': 'None'}
    resp = client.post(f'/company/{comp.id}', data=payload, follow_redirects=True)
    print('POST anon status:', resp.status_code)
    after = Review.query.filter_by(company_id=comp.id).count()
    print('After post count:', after)
    # duplicate
    resp2 = client.post(f'/company/{comp.id}', data=payload, follow_redirects=True)
    print('POST duplicate status:', resp2.status_code)
    after2 = Review.query.filter_by(company_id=comp.id).count()
    print('After duplicate attempt count:', after2)

    # logged-in user duplicate protection
    user = User(email='checkuser@example.com')
    user.set_password('pw', bcrypt)
    db.session.add(user); db.session.commit()
    # login via test client
    login = client.post('/login', data={'email': user.email, 'password': 'pw'}, follow_redirects=True)
    print('\nLogin status for checkuser:', login.status_code)
    # post review as logged-in
    resp = client.post(f'/company/{comp.id}', data={'rating': '5', 'job_title': 'Auth', 'pros': 'x', 'cons': 'y'}, follow_redirects=True)
    print('POST logged-in status:', resp.status_code)
    # try to post again as same user
    resp = client.post(f'/company/{comp.id}', data={'rating': '2', 'job_title': 'Auth2', 'pros': 'a', 'cons': 'b'}, follow_redirects=True)
    print('POST logged-in duplicate attempt status:', resp.status_code)
    print('Reviews by user:', Review.query.filter_by(company_id=comp.id, user_id=user.id).count())

print('\nFinished debug checks')
