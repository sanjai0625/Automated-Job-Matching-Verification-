from web_app import create_app, db
from web_app.models import Company

app = create_app(config_object={
    'TESTING': True,
    'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
    'WTF_CSRF_ENABLED': False,
})

with app.app_context():
    db.create_all()
    c1 = Company(name='Alpha Inc', description='Alpha company')
    c2 = Company(name='Beta LLC', description='Beta company')
    db.session.add_all([c1, c2])
    db.session.commit()
    client = app.test_client()
    r = client.get('/')
    print('status', r.status_code)
    print('contains Alpha', 'Alpha Inc' in r.get_data(as_text=True))
    print('body snippet:\n')
    print(r.get_data(as_text=True)[:1200])
