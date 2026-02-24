import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
bcrypt = Bcrypt()


def create_app(config_object='web_app.config.Config'):
	"""Application factory.

	Initializes extensions and registers blueprints.
	"""
	app = Flask(__name__, instance_relative_config=False)
	app.config.from_object(config_object)

	# check database connectivity early and apply a development fallback
	try:
		uri = app.config.get('SQLALCHEMY_DATABASE_URI')
		if uri:
			# quick attempt to establish a raw connection to validate DB credentials
			engine = create_engine(uri)
			conn = engine.connect()
			conn.close()
	except Exception as exc:  # pragma: no cover - environment-dependent behavior
		app.logger.warning('Unable to reach database (%s).', exc)
		# Allow a fallback to a local sqlite file in DEBUG mode or when env var set
		allowed = os.environ.get('FLASK_SQLITE_FALLBACK', None)
		if allowed is None:
			# In development it's usually safe to fall back — also enable automatic
			# fallback by default if the configured DB points to localhost/127.0.0.1
			local_db = False
			try:
				if 'localhost' in uri or '127.0.0.1' in uri:
					local_db = True
			except Exception:
				local_db = False

			allowed = '1' if (app.config.get('DEBUG', False) or local_db) else '0'

		if str(allowed).lower() in ('1', 'true', 'yes'):
			fallback = os.environ.get('SQLITE_FALLBACK_URI', 'sqlite:///' + os.path.join(os.getcwd(), 'dev.db'))
			app.logger.warning('Falling back to SQLite database at %s', fallback)
			app.config['SQLALCHEMY_DATABASE_URI'] = fallback
			_fell_back_to_sqlite = True

	# initialize extensions
	db.init_app(app)
	migrate.init_app(app, db)
	login_manager.init_app(app)
	bcrypt.init_app(app)

	# sensible login defaults
	login_manager.login_view = 'auth.login'
	login_manager.login_message_category = 'info'

	# Root route: show a list of all companies.
	# Defined before registering the jobs blueprint so it wins the '/' route.
	@app.route('/')
	def _root():
		from flask import render_template
		from .models import Company

		companies = Company.query.order_by(Company.name).all()
		# show top-rated companies - simple sort by average_rating
		top_companies = sorted([c for c in companies if c.average_rating is not None], key=lambda x: x.average_rating, reverse=True)[:6]
		return render_template('companies.html', companies=companies, top_companies=top_companies)

	# register blueprints (imported here to avoid circular imports)
	from .auth.routes import auth_bp
	from .jobs.routes import jobs_bp
	from .companies.routes import companies_bp

	app.register_blueprint(auth_bp)
	app.register_blueprint(jobs_bp)
	app.register_blueprint(companies_bp)

	# If we fell back to SQLite earlier, auto-create tables so the app won't
	# show "no such table" errors on first request. Also allow create-all in
	# DEBUG when using SQLite.
	_fell_back_to_sqlite = locals().get('_fell_back_to_sqlite', False)
	is_sqlite_uri = app.config.get('SQLALCHEMY_DATABASE_URI', '').startswith('sqlite')
	if is_sqlite_uri and (_fell_back_to_sqlite or app.config.get('DEBUG', False) or str(os.environ.get('FLASK_SQLITE_FALLBACK', '0')).lower() in ('1', 'true', 'yes')):
		with app.app_context():
			try:
				db.create_all()
				app.logger.info('SQLite in use — ensured tables exist (db.create_all()).')
			except Exception as exc:  # pragma: no cover - environment dependent
				app.logger.warning('Failed to auto-create SQLite tables: %s', exc)

			# Development helper: when falling back to SQLite, detect missing
			# columns (caused by evolving models) and try to add them with
			# ALTER TABLE ADD COLUMN for a smoother dev experience. This is
			# intentionally conservative and only runs in development/fallback
			# situations. For production you should use Alembic migrations.
			try:
				from sqlalchemy import inspect, text
				inspector = inspect(db.engine)
				# helper to add a missing column
				def add_column_if_missing(table, column_name, sql_type):
					cols = [c['name'] for c in inspector.get_columns(table)]
					if column_name not in cols:
						app.logger.info('Adding missing column %s.%s (dev auto-migration)', table, column_name)
						with db.engine.connect() as conn:
							conn.execute(text(f'ALTER TABLE {table} ADD COLUMN {column_name} {sql_type}'))
							conn.commit()

				# Users table: add phone + verification columns (safe defaults)
				add_column_if_missing('users', 'user_purpose', 'VARCHAR(20)')
				add_column_if_missing('users', 'phone_number', 'VARCHAR(30)')
				add_column_if_missing('users', 'phone_verified', 'INTEGER DEFAULT 0 NOT NULL')
				add_column_if_missing('users', 'phone_verified_at', 'DATETIME')
				add_column_if_missing('users', 'phone_otp', 'VARCHAR(10)')
				add_column_if_missing('users', 'phone_otp_expires_at', 'DATETIME')
				add_column_if_missing('users', 'aadhaar_phone_verified', 'INTEGER DEFAULT 0 NOT NULL')
				add_column_if_missing('users', 'aadhaar_phone_verified_at', 'DATETIME')

				# Company table: add claim/owner fields if missing
				add_column_if_missing('companies', 'owner_id', 'INTEGER')
				add_column_if_missing('companies', 'is_verified', 'INTEGER DEFAULT 0 NOT NULL')
				add_column_if_missing('companies', 'claim_token', 'VARCHAR(128)')
				add_column_if_missing('companies', 'claim_token_expires_at', 'DATETIME')
				add_column_if_missing('companies', 'claim_requested_by_id', 'INTEGER')
				# Job listings: add deadline column
				add_column_if_missing('job_listings', 'deadline', 'DATETIME')
			except Exception as exc:  # pragma: no cover - best effort helper
				app.logger.warning('SQLite auto-migration helper failed: %s', exc)

	# (root route moved earlier so jobs.index doesn't shadow landing)

	return app
