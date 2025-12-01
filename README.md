# Flask Job Portal — Refactor

This repository is a small job board demo refactored to use Flask best-practices:

- Application factory pattern
- Blueprints for auth and jobs
- SQLAlchemy ORM models (PostgreSQL recommended)
- Flask-Login + Flask-Bcrypt for secure authentication
- Flask-Migrate (Alembic) for migrations
- Tailwind CSS for responsive UI

Quick commands (Windows PowerShell):

1) Create virtualenv and install deps

```powershell
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
pip install -r web_app\requirements.txt
```

2) Create DB and set DATABASE_URL or DB_* env vars

3) Initialize migrations (first time):

```powershell
set FLASK_APP=web_app.app
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

4) Create tables (if you prefer simple create_all in dev):

```powershell
python -m web_app.init_db
```

5) Run development server

```powershell
python -m web_app.app
```

If you prefer to use the Flask CLI, make sure to run it from the activated virtualenv or run it with the venv python directly (otherwise `flask` may point to a system Python which lacks project dependencies).

Recommended (PowerShell) — activate venv first:

```powershell
.\.venv\Scripts\Activate.ps1
flask run
```

Or run the flask CLI through the venv python directly (works without activating):

```powershell
.\.venv\Scripts\python.exe -m flask run
```

If you get a ModuleNotFoundError such as "No module named 'flask_sqlalchemy'" when running `flask run`, it usually means you ran `flask` using a different Python installation than the one where the project dependencies are installed. The commands above will avoid that.

Convenience script
------------------
To make it easier on Windows, there are helper scripts that start the app using the project's virtualenv Python so you won't see the import error:

PowerShell (recommended):

```powershell
.\scripts\run_local.ps1
```

Batch (legacy Windows):

```powershell
.\scripts\run_local.bat
```

These helper scripts will ensure the project .venv Python is used to run the Flask app and thus avoid ModuleNotFoundError issues when `flask run` is executed with the wrong interpreter.

Notes:
- Legacy MySQL-based helpers were archived into `web_app/legacy/` to avoid confusion.
- For production, run behind a WSGI server (eg: gunicorn) and expose SECRET and DATABASE credentials via environment variables / secrets manager.

Handling DB connection failures (common during local dev)
-----------------------------------------------------

If your configured PostgreSQL server is not running (psycopg2 raises a connection refused error), the app will now:

- Try a quick DB connection check at startup and log a helpful warning.
- If running in DEBUG mode the factory will automatically fall back to a local SQLite file-based DB (`dev.db`) unless you disable fallback.

Control the behavior using environment variables:

- `FLASK_SQLITE_FALLBACK` — set to `0` or `false` to disable automatic fallback. By default it's enabled when `DEBUG` is true.
- `SQLITE_FALLBACK_URI` — set your own fallback SQLAlchemy URI (example: `sqlite:///C:/tmp/dev.db`).

If you'd rather always run against Postgres, start your DB service, then run migrations and start the app as shown above.

Automatic SQLite table creation
--------------------------------

When the app falls back to SQLite during development, it will automatically call `db.create_all()` to create any missing tables so the site can be used immediately (handy for local development). This only happens when fallback is enabled (see `FLASK_SQLITE_FALLBACK`) or in DEBUG mode with a local DB.

If you prefer to use migrations even for local SQLite, run the usual `flask db migrate` and `flask db upgrade` steps instead of relying on `db.create_all()`.

New: Random company landing

Opening the site root (`/`) now displays a professional landing page that highlights a randomly selected company (if any exist) and provides two primary actions: "Post a Job" (prefills the company name on the post form) and "Write a Review" (anchors to the review form on the company page). This helps surface companies and makes it fast for visitors to either leave a review or post an opening. Note: posting jobs and leaving reviews both require signing in — clicking either action from a guest will take you to the login/registration page and return you to the form after successful login.

Reviews require authentication
---------------------------------------

To improve accountability and reduce abuse, posting reviews now requires a signed-in account. If a guest clicks "Write a Review" they will be redirected to the login / registration page and returned to the review form after signing in (the app preserves the `next` destination and any anchors such as `#write-review`).

Logged-in users are limited to one review per company (one account → one review per company). If you prefer anonymous submissions in the future, add anti-spam protections (CAPTCHA, rate-limiting, or email verification) before doing so.

Role restriction: jobs vs reviews
--------------------------------

This project enforces a separation of roles: an account that posts job listings cannot post reviews, and an account that posts reviews cannot create job listings. This helps reduce conflicts of interest and improve content integrity in demos. If you need both capabilities, use separate accounts or contact support to request an exception.

reCAPTCHA (optional, recommended for production)
-----------------------------------------------

To enable Google reCAPTCHA for the review form set the following environment variables in your production environment:

- ENABLE_RECAPTCHA=1
- RECAPTCHA_SITE_KEY=<your-site-key>
- RECAPTCHA_SECRET_KEY=<your-secret-key>

The application will render the reCAPTCHA widget on the company review form when enabled and perform server-side verification before accepting reviews. In automated tests and local development this is disabled by default so tests won't be blocked.

Seeding note: The seeder now creates several (2-5) sample reviews per company so sentiment-derived ratings are based on multiple data points making the spotlight metrics more useful in demo mode.

Company-specific views
----------------------

You can now view company-specific pages that show only reviews or only job postings for a company. Useful quick links are available throughout the UI (landing, company page):

- Reviews only: `/company/<company_id>/reviews`
- Jobs only: `/company/<company_id>/jobs`

These pages make it easier for visitors to focus on reviews or open positions for a given company.

Company claim / verification (owner badges) and logo uploads
-----------------------------------------------------------

Companies can now be claimed by registered accounts. Claim flow (demo):

- A logged-in user can click "Claim this company" on a company profile.
- The app generates a short-lived verification token (demo) and the claim request is recorded. In a production setup an email is sent to the company owner with the token.
- Visiting `/company/<id>/claim/verify?token=<token>` verifies ownership and grants a verified badge.

Company owners can upload a small logo image (stored in `static/uploads/` in dev) from the company page. Only the verified owner can upload/update the logo.

Tests cover the claim/verify flow and logo upload behavior.

Phone + Aadhaar-backed verification (privacy-first)
------------------------------------------------

This project includes a privacy-first verification flow to confirm a candidate's phone number matches both the account's registered phone and their Aadhaar-linked phone number, while respecting legal and privacy constraints:

- The app never requests, stores, or logs Aadhaar numbers or any identifying Aadhaar attributes.
- Verification is performed through a pluggable, authorized verification adapter (development default: a safe mock). In production, replace the mock with an adapter that uses a legally authorized channel (for example, government-approved eKYC endpoints) and secure credentials.
- The database only stores boolean metadata about whether the phone has been verified and whether the Aadhaar-backed check succeeded — no Aadhaar data lives in the app.

Developer notes:
- Use the `VERIFICATION_ADAPTER` and `VERIFICATION_API_KEY` environment variables to configure a production adapter.
- Keep an audit trail of verification actions and the provider response IDs in a secure, access-controlled store if required by your legal/compliance team (do not store raw Aadhaar numbers).

