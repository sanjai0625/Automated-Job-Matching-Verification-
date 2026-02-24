from web_app import create_app, db
from web_app.models import Company

app = create_app()
with app.app_context():
    existing_names = {c.name for c in Company.query.all()}
    new_companies = [
        {'name': 'TCS (Tata Consultancy Services)', 'description': 'Global leader in IT services and consulting.'},
        {'name': 'Wipro', 'description': 'Leading provider of IT solutions and services.'},
        {'name': 'Infosys', 'description': 'Global consulting, technology and next-generation digital services.'},
        {'name': 'HCL Technologies', 'description': 'Global technology company providing software and IT services.'},
        {'name': 'Cognizant', 'description': 'Professional services company transforming businesses.'},
        {'name': 'Accenture', 'description': 'Global professional services company.'},
        {'name': 'IBM India', 'description': 'Technology and consulting services.'},
        {'name': 'Microsoft India', 'description': 'Technology solutions and cloud services.'},
        {'name': 'Google India', 'description': 'Internet services and products.'},
        {'name': 'Amazon India', 'description': 'E-commerce and cloud computing.'},
    ]
    added = 0
    for c in new_companies:
        if c['name'] not in existing_names:
            comp = Company(name=c['name'], description=c['description'])
            db.session.add(comp)
            added += 1
    if added > 0:
        db.session.commit()
        print(f'Added {added} new companies.')
    else:
        print('No new companies to add.')