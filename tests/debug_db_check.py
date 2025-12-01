import sys
sys.path.append(r'C:\Users\ASUS\OneDrive\文档\my_project')

from web_app import create_app, db
from web_app.models import Company
from sqlalchemy import func

class TestConfig:
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = False

app = create_app(config_object=TestConfig)
with app.app_context():
    db.create_all()
    c1 = Company(name='Alpha Inc', description='Alpha company')
    c2 = Company(name='Beta LLC', description='Beta company')
    db.session.add_all([c1, c2])
    db.session.commit()

    try:
        client = app.test_client()
        company = Company.query.order_by(func.random()).first()
        print('Random company selected:', company.name if company else None)
        r = client.get('/')
        print('ROOT RESPONSE STATUS:', r.status_code)
        txt = r.get_data(as_text=True)
        print('ROOT BODY CONTAINS Post a Job:', 'Post a Job' in txt)
        print('ROOT BODY CONTAINS Write a Review:', 'Write a Review' in txt)
        print('\nROOT BODY SNIPPET:\n', txt[:800])
    except Exception as e:
        print('Exception during random select:', e)
