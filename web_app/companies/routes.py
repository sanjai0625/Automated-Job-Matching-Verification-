from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from ..models import Company, Review, JobListing
from ..sentiment_module import analyze_sentiment
from .. import db
from ..forms import ReviewForm

companies_bp = Blueprint('companies', __name__, url_prefix='')


@companies_bp.route('/companies')
def list_companies():
    search_query = request.args.get('search', '').strip()
    
    if search_query:
        # Filter companies by name containing the search query (case-insensitive)
        companies = Company.query.filter(Company.name.ilike(f'%{search_query}%')).order_by(Company.name).all()
        
        # If exactly one company matches, redirect to its detail page
        if len(companies) == 1:
            return redirect(url_for('companies.company_detail', company_id=companies[0].id))
    else:
        companies = Company.query.order_by(Company.name).all()
    
    # show top-rated companies - simple sort by average_rating
    top = sorted([c for c in companies if c.average_rating is not None], key=lambda x: x.average_rating, reverse=True)[:6]
    return render_template('companies.html', companies=companies, top_companies=top, search_query=search_query)


@companies_bp.route('/company/<int:company_id>', methods=['GET', 'POST'])
def company_detail(company_id):
    company = Company.query.get_or_404(company_id)
    form = ReviewForm()

    if form.validate_on_submit():
        # Only allow authenticated users to submit reviews (require login)
        from flask import url_for
        if not current_user.is_authenticated:
            # Redirect to login page and preserve the return destination
            return redirect(url_for('auth.login', next=url_for('companies.company_detail', company_id=company.id) + '#write-review'))
        # allow anonymous reviews as well as submissions from logged-in users
        rating = int(form.rating.data)
        job_title = (form.job_title.data or '').strip()
        pros = (form.pros.data or '').strip()
        cons = (form.cons.data or '').strip()

        # prevent users who have posted job listings from posting reviews
        if current_user.is_authenticated:
            existing_job = JobListing.query.filter_by(user_id=current_user.id).first()
            if existing_job:
                flash('Accounts that post jobs cannot post reviews. Use a different account or contact support.', 'danger')
                return redirect(url_for('companies.company_detail', company_id=company.id))

        # duplicate checks
        if current_user.is_authenticated:
            existing = Review.query.filter_by(company_id=company.id, user_id=current_user.id).first()
            if existing:
                flash('You have already submitted a review for this company.', 'danger')
                return redirect(url_for('companies.company_detail', company_id=company.id))
        else:
            # anonymous: avoid exact-duplicate entries (same content + rating)
            existing = Review.query.filter_by(company_id=company.id, user_id=None, rating=rating, job_title=job_title, pros=pros, cons=cons).first()
            if existing:
                flash('A very similar review already exists — duplicate submissions are not allowed.', 'danger')
                return redirect(url_for('companies.company_detail', company_id=company.id))

        # If reCAPTCHA is enabled, validate the token before accepting the review
        from flask import current_app
        if current_app.config.get('ENABLE_RECAPTCHA'):
            token = request.form.get('g-recaptcha-response')
            if not token:
                flash('reCAPTCHA verification required.', 'danger')
                return redirect(url_for('companies.company_detail', company_id=company.id))

            # server-side verification against Google's API
            try:
                import urllib.request, urllib.parse, json
                secret = current_app.config.get('RECAPTCHA_SECRET_KEY', '')
                data = urllib.parse.urlencode({'secret': secret, 'response': token}).encode()
                resp = urllib.request.urlopen('https://www.google.com/recaptcha/api/siteverify', data=data, timeout=5)
                verification = json.loads(resp.read().decode())
                if not verification.get('success'):
                    flash('reCAPTCHA verification failed.', 'danger')
                    return redirect(url_for('companies.company_detail', company_id=company.id))
            except Exception:
                flash('reCAPTCHA verification error — try again later.', 'danger')
                return redirect(url_for('companies.company_detail', company_id=company.id))

        # analyze sentiment from the provided review fields and attach score
        text_blob = ' '.join(filter(None, [job_title, pros, cons]))
        sentiment = analyze_sentiment(text_blob)

        review = Review(
            company_id=company.id,
            user_id=current_user.id,
            rating=rating,
            job_title=job_title,
            pros=pros,
            cons=cons,
            sentiment_score=sentiment.get('score') if sentiment else None,
        )
        db.session.add(review)
        db.session.commit()
        flash('Review added — thank you!', 'success')
        return redirect(url_for('companies.company_detail', company_id=company.id))

    reviews = company.reviews
    # Compute basic metrics for the template
    real_rating = company.average_rating if company.average_rating is not None else 0
    total_reviews = len(reviews)
    # Fetch job listings for this company, split into active and old
    from datetime import datetime
    all_jobs = JobListing.query.filter_by(company=company.name).order_by(JobListing.created_at.desc()).all()
    now = datetime.utcnow()
    # Active = has a future deadline; Old = no deadline OR deadline has passed
    active_jobs = [j for j in all_jobs if j.deadline is not None and j.deadline >= now]
    expired_jobs = [j for j in all_jobs if j.deadline is None or j.deadline < now]
    jobs = active_jobs[:5]  # show up to 5 active on company page
    
    # Fetch latest external job postings from job APIs (e.g., Adzuna, etc.)
    external_jobs = JobListing.query.filter(
        JobListing.company == company.name,
        JobListing.external_source.isnot(None)
    ).order_by(JobListing.created_at.desc()).limit(5).all()
    
    return render_template('company.html', company=company, reviews=reviews, form=form,
                           real_rating=real_rating, total_reviews=total_reviews,
                           jobs=jobs, expired_jobs=expired_jobs, external_jobs=external_jobs)



@companies_bp.route('/company/<int:company_id>/claim', methods=['POST'])
def company_claim(company_id):
    """Start a claim request for this company (requires login)."""
    from flask import current_app
    if not current_user.is_authenticated:
        flash('You must be logged in to claim a company.', 'danger')
        return redirect(url_for('auth.login', next=url_for('companies.company_detail', company_id=company_id)))

    company = Company.query.get_or_404(company_id)
    if company.owner_id:
        flash('This company has already been claimed.', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    # generate a demo claim token (in production this would be emailed)
    import secrets
    from datetime import datetime, timedelta
    token = secrets.token_urlsafe(24)
    company.claim_token = token
    company.claim_token_expires_at = datetime.utcnow() + timedelta(days=2)
    company.claim_requested_by_id = current_user.id
    db.session.commit()

    # For local demo/tests we display the token to the user (normally we'd email it)
    flash('Claim requested — verification token generated. Check your account actions to complete verification (demo).', 'success')
    return redirect(url_for('companies.company_detail', company_id=company_id))


@companies_bp.route('/company/<int:company_id>/claim/verify')
def company_claim_verify(company_id):
    token = request.args.get('token')
    company = Company.query.get_or_404(company_id)
    if not token or not company.claim_token:
        flash('Invalid or missing verification token.', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    from datetime import datetime
    if company.claim_token != token or (company.claim_token_expires_at and company.claim_token_expires_at < datetime.utcnow()):
        flash('Verification failed: token invalid or expired.', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    # Make claim official
    company.owner_id = company.claim_requested_by_id
    company.is_verified = True
    company.claim_token = None
    company.claim_token_expires_at = None
    company.claim_requested_by_id = None
    db.session.commit()
    flash('Company verified and now owned by your account. Badge applied.', 'success')
    return redirect(url_for('companies.company_detail', company_id=company_id))


@companies_bp.route('/company/<int:company_id>/logo', methods=['POST'])
def company_upload_logo(company_id):
    # only owners can upload logos
    if not current_user.is_authenticated:
        flash('Login required to upload files', 'danger')
        return redirect(url_for('auth.login', next=url_for('companies.company_detail', company_id=company_id)))

    company = Company.query.get_or_404(company_id)
    if company.owner_id != current_user.id:
        flash('Only the company owner can upload a logo.', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    from flask import current_app
    file = request.files.get('logo')
    if not file:
        flash('No file uploaded', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    from werkzeug.utils import secure_filename
    import os, time
    filename = secure_filename(file.filename)
    if not filename:
        flash('Invalid filename', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    uploads = os.path.join(current_app.static_folder, 'uploads')
    os.makedirs(uploads, exist_ok=True)
    dest_name = f"company_{company.id}_{int(time.time())}_{filename}"
    dest_path = os.path.join(uploads, dest_name)
    file.save(dest_path)

    # store relative path in model
    company.logo_url = f"/static/uploads/{dest_name}"
    db.session.commit()
    flash('Logo uploaded and saved.', 'success')
    return redirect(url_for('companies.company_detail', company_id=company_id))



@companies_bp.route('/company/<int:company_id>/careers-url', methods=['POST'])
def company_set_careers_url(company_id):
    """Allow company owner to set the official careers/jobs page URL."""
    if not current_user.is_authenticated:
        flash('Login required.', 'danger')
        return redirect(url_for('auth.login', next=url_for('companies.company_detail', company_id=company_id)))

    company = Company.query.get_or_404(company_id)
    if company.owner_id != current_user.id:
        flash('Only the company owner can update this.', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    careers_url = request.form.get('careers_url', '').strip()
    if not careers_url:
        flash('Please provide a valid URL.', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    # Basic URL validation (must start with http:// or https://)
    if not (careers_url.startswith('http://') or careers_url.startswith('https://')):
        flash('URL must start with http:// or https://', 'danger')
        return redirect(url_for('companies.company_detail', company_id=company_id))

    company.careers_url = careers_url
    db.session.commit()
    flash('Careers page URL saved successfully!', 'success')
    return redirect(url_for('companies.company_detail', company_id=company_id))



@companies_bp.route('/company/<int:company_id>/reviews')
def company_reviews(company_id):
    """Show reviews-only view for a company"""
    company = Company.query.get_or_404(company_id)
    reviews = Review.query.filter_by(company_id=company.id).order_by(Review.id.desc()).all()
    return render_template('company_reviews.html', company=company, reviews=reviews)
@companies_bp.route('/company/<int:company_id>/career-predictor', methods=['GET', 'POST'])
def career_predictor(company_id):
    """AI Career Path Predictor for a company."""
    company = Company.query.get_or_404(company_id)

    from ..career_predictor import get_personalized_prediction

    prediction = None
    form_experience = None
    relevant_reviews = []

    if request.method == 'POST':
        experience_years = int(request.form.get('experience_years', 0))
        similar_role = request.form.get('similar_role', 'Software Engineer')

        # Get all reviews for this company
        all_reviews = Review.query.filter_by(company_id=company.id).all()

        # Filter reviews relevant to the selected role
        relevant_reviews = [r for r in all_reviews if r.job_title and similar_role.lower() in r.job_title.lower()]

        prediction = get_personalized_prediction(experience_years, relevant_reviews if relevant_reviews else all_reviews, similar_role)
        form_experience = experience_years

    return render_template('career_predictor.html', company=company, prediction=prediction, form_experience=form_experience, relevant_reviews=relevant_reviews)


@companies_bp.route('/company/<int:company_id>/jobs')
def company_jobs(company_id):
    """Show job-postings-only view for a company, split into active and expired."""
    from datetime import datetime
    company = Company.query.get_or_404(company_id)
    all_jobs = JobListing.query.filter_by(company=company.name).order_by(JobListing.created_at.desc()).all()
    now = datetime.utcnow()
    active_jobs = [j for j in all_jobs if j.deadline is None or j.deadline >= now]
    expired_jobs = [j for j in all_jobs if j.deadline is not None and j.deadline < now]
    return render_template('company_jobs.html', company=company,
                           jobs=active_jobs, active_jobs=active_jobs, expired_jobs=expired_jobs)

