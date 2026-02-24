from datetime import datetime
from flask_login import UserMixin
from . import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    # optional phone and verification flags
    phone_number = db.Column(db.String(30), nullable=True)
    phone_verified = db.Column(db.Boolean, default=False, nullable=False)
    phone_verified_at = db.Column(db.DateTime, nullable=True)
    # phone OTP for verification (stored short-lived for demo/testing only)
    phone_otp = db.Column(db.String(10), nullable=True)
    phone_otp_expires_at = db.Column(db.DateTime, nullable=True)
    # Only store boolean metadata about Aadhaar verification — never store Aadhaar
    aadhaar_phone_verified = db.Column(db.Boolean, default=False, nullable=False)
    aadhaar_phone_verified_at = db.Column(db.DateTime, nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)
    user_purpose = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # relationship to job listings
    job_listings = db.relationship('JobListing', back_populates='poster', cascade='all, delete-orphan')

    def set_password(self, plaintext, bcrypt):
        self.password_hash = bcrypt.generate_password_hash(plaintext).decode('utf-8')

    def check_password(self, plaintext, bcrypt):
        if not self.password_hash:
            return False
        return bcrypt.check_password_hash(self.password_hash, plaintext)


class JobListing(db.Model):
    __tablename__ = 'job_listings'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    company = db.Column(db.String(255), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    salary = db.Column(db.Numeric(precision=12, scale=2), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    deadline = db.Column(db.DateTime, nullable=True)  # application deadline

    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    poster = db.relationship('User', back_populates='job_listings')

    # job verification counters
    vouch_count = db.Column(db.Integer, default=0, nullable=False)
    report_count = db.Column(db.Integer, default=0, nullable=False)
    
    # External job source tracking
    external_source = db.Column(db.String(50), nullable=True)  # e.g., 'jsearch', 'adzuna', None for local
    external_job_id = db.Column(db.String(255), nullable=True)  # External API job ID
    # Full external URL to the official job posting (when available)
    external_url = db.Column(db.String(2048), nullable=True)

    @property
    def trust_score(self):
        """Simple trust score: vouches - reports (can be expanded later)."""
        return (self.vouch_count or 0) - (self.report_count or 0)

    def is_suspected_scam(self):
        """Heuristic: suspected scam when report_count > vouch_count and report_count > 3."""
        return (self.report_count or 0) > (self.vouch_count or 0) and (self.report_count or 0) > 3

    @property
    def external_link(self):
        """Return the external URL for this job if available. If the stored
        external_url looks like a relative path attempt to prefix with company
        website where possible; otherwise return None.
        """
        if not self.external_url:
            return None
        url = (self.external_url or '').strip()
        if not url:
            return None
        # If it's already an absolute URL, return it
        if url.lower().startswith('http://') or url.lower().startswith('https://'):
            return url
        # Fallback: if company has a website, join paths
        if hasattr(self, 'company') and self.company:
            # Note: `company` here is a name string; try to find Company model relationship is not present
            return url
        return url


class Company(db.Model):
    __tablename__ = 'companies'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    logo_url = db.Column(db.String(1024), nullable=True)
    # Ownership & verification fields
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    # Claim request information (for demo: token stored until verified)
    claim_token = db.Column(db.String(128), nullable=True)
    claim_token_expires_at = db.Column(db.DateTime, nullable=True)
    claim_requested_by_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    description = db.Column(db.Text, nullable=True)
    website = db.Column(db.String(1024), nullable=True)
    # Official careers/jobs page URL for the company
    careers_url = db.Column(db.String(1024), nullable=True)

    reviews = db.relationship('Review', back_populates='company', cascade='all, delete-orphan')

    @property
    def average_rating(self):
        if not self.reviews:
            return None
        total = sum(r.rating for r in self.reviews)
        return round(total / len(self.reviews), 2)

    @property
    def sentiment_rating(self):
        """Compute a sentiment-derived rating from stored review sentiment scores.

        sentiment_score values are expected to be in range ~0.0-1.0 (per our
        sentiment_module). This returns a 1-5 scaled value based on the average
        sentiment_score across reviews that have a sentiment_score set.
        """
        if not self.reviews:
            return None
        scores = [r.sentiment_score for r in self.reviews if r.sentiment_score is not None]
        if not scores:
            return None
        avg = sum(scores) / len(scores)
        # scale 0.0-1.0 -> 0.0-5.0, but map to 1-5 range so neutral (0.5) ~= 2.5
        scaled = avg * 5.0
        return round(scaled, 2)

    # relationships for owner & claim requester
    owner = db.relationship('User', foreign_keys=[owner_id], backref='owned_companies')
    claim_requested_by = db.relationship('User', foreign_keys=[claim_requested_by_id])


class Review(db.Model):
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    rating = db.Column(db.Integer, nullable=False)
    sentiment_score = db.Column(db.Float, nullable=True)
    job_title = db.Column(db.String(255), nullable=True)
    pros = db.Column(db.Text, nullable=True)
    cons = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    company = db.relationship('Company', back_populates='reviews')
    author = db.relationship('User')


class Comment(db.Model):
    __tablename__ = 'comments'

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job_listings.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    author = db.relationship('User')
    job = db.relationship('JobListing', backref='comments')


class JobVote(db.Model):
    __tablename__ = 'job_votes'

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job_listings.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    vote_type = db.Column(db.String(10), nullable=False)  # 'vouch' or 'report'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('job_id', 'user_id', name='unique_user_job_vote'),)


@login_manager.user_loader
def load_user(user_id):
    try:
        return User.query.get(int(user_id))
    except Exception:
        return None
