from web_app import create_app, db
from web_app.models import Company

AppConfig = type('C',(object,),{
    'TESTING': True,
    'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
    'SQLALCHEMY_TRACK_MODIFICATIONS': False,
    'SECRET_KEY': 'test',
    'WTF_CSRF_ENABLED': False,
})

app = create_app(config_object=AppConfig)
with app.app_context():
    db.create_all()
    c1 = Company(name='Alpha Inc', description='Alpha company')
    c2 = Company(name='Beta LLC', description='Beta company')
    db.session.add_all([c1, c2])
    db.session.commit()

    client = app.test_client()
    r = client.get('/')
    print('status', r.status_code)
    print('len body', len(r.data))
    body = r.get_data(as_text=True)
    print('--- body start ---')
    print(body[:1200])
    print('--- body end ---')
