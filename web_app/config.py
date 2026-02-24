import os


class Config:
    """Application configuration using environment variables with sensible defaults.

    Important: SQLALCHEMY_DATABASE_URI must use a postgresql+psycopg2 connection string.
    """
    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"

    DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
    DB_NAME = os.environ.get("DB_NAME", "fake_job_portal")
    DB_USER = os.environ.get("DB_USER", "python_app")
    DB_PASS = os.environ.get("DB_PASS", "0608")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Use a strong secret key in production (set using env var FLASK_SECRET)
    SECRET_KEY = os.environ.get("FLASK_SECRET", "a-super-secret-key-for-development")

    # Security / auth settings
    BCRYPT_LOG_ROUNDS = int(os.environ.get("BCRYPT_LOG_ROUNDS", "12"))

    # Optional Google reCAPTCHA (set in production) — disabled by default.
    ENABLE_RECAPTCHA = os.environ.get('ENABLE_RECAPTCHA', '0').lower() in ('1', 'true', 'yes')
    RECAPTCHA_SITE_KEY = os.environ.get('RECAPTCHA_SITE_KEY', '')
    RECAPTCHA_SECRET_KEY = os.environ.get('RECAPTCHA_SECRET_KEY', '')

    # Flask-WTF reCAPTCHA configuration
    WTF_CSRF_ENABLED = True
    RECAPTCHA_PUBLIC_KEY = RECAPTCHA_SITE_KEY
    RECAPTCHA_PRIVATE_KEY = RECAPTCHA_SECRET_KEY

    # Verification adapter selection. 'mock' is used for development/testing.
    VERIFICATION_ADAPTER = os.environ.get('VERIFICATION_ADAPTER', 'mock')
    # In production, configure credentials for the authorized verification provider
    VERIFICATION_API_KEY = os.environ.get('VERIFICATION_API_KEY', '')
