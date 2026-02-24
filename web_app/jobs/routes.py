from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from ..models import JobListing, Comment, Company, JobVote
from sqlalchemy.exc import SQLAlchemyError
from flask import current_app
from .. import db
from ..forms import JobPostForm

jobs_bp = Blueprint('jobs', __name__, url_prefix='')


@jobs_bp.route('/jobs')
def index():
    try:
        # Get filter parameter
        job_filter = request.args.get('filter', 'all')  # all, local, external
        
        if job_filter == 'local':
            # Show only local jobs (external_source is None)
            listings = JobListing.query.filter(JobListing.external_source == None).order_by(JobListing.created_at.desc()).limit(50).all()
        elif job_filter == 'external':
            # Show only external jobs
            listings = JobListing.query.filter(JobListing.external_source != None).order_by(JobListing.created_at.desc()).limit(50).all()
        else:
            # Show all jobs (default)
            listings = JobListing.query.order_by(JobListing.created_at.desc()).limit(50).all()
        
        companies = Company.query.all()
        top_companies = sorted([c for c in companies if c.average_rating is not None], key=lambda x: c.average_rating, reverse=True)[:6]
    except SQLAlchemyError as exc:
        current_app.logger.warning('Database query failed in index(): %s', exc)
        flash('Database unavailable — running in read-only/fallback mode.', 'danger')
        listings = []
        top_companies = []
    return render_template('index.html', listings=listings, user_email=(current_user.email if current_user.is_authenticated else None), top_companies=top_companies, job_filter=request.args.get('filter', 'all'))


@jobs_bp.route('/job/<int:job_id>')
def detail(job_id):
    try:
        job = JobListing.query.get_or_404(job_id)
    except SQLAlchemyError as exc:
        current_app.logger.warning('Database query failed in detail(): %s', exc)
        flash('Database unavailable — could not fetch job', 'danger')
        abort(503)
    # Provide a comment form for the template
    from ..forms import CommentForm
    form = CommentForm()
    return render_template('job_detail.html', job=job, form=form)






@jobs_bp.route('/post', methods=['GET', 'POST'])
@login_required
def post():
    form = JobPostForm()
    # allow pre-filling the company from a query parameter (useful for landing)
    from flask import request
    if request.method == 'GET' and request.args.get('company'):
        form.company.data = request.args.get('company')
    if form.validate_on_submit():
        # prevent users who have posted reviews from posting jobs (one role per account)
        from ..models import Review
        existing_review = Review.query.filter_by(user_id=current_user.id).first()
        if existing_review:
            flash('Accounts that post reviews cannot create job listings. Use a different account or contact support.', 'danger')
            return render_template('post_job.html', form=form)
        listing = JobListing(
            title=form.title.data,
            company=form.company.data,
            location=form.location.data,
            salary=form.salary.data if form.salary.data is not None else None,
            description=form.description.data,
            user_id=current_user.id,
            deadline=form.deadline.data if form.deadline.data else None,
        )
        try:
            db.session.add(listing)
            db.session.commit()
        except SQLAlchemyError as exc:
            db.session.rollback()
            current_app.logger.error('Failed to save listing: %s', exc)
            flash('Failed to save listing — database unavailable', 'danger')
            return render_template('post_job.html', form=form)
        flash('Job listing posted successfully.', 'success')
        return redirect(url_for('jobs.index'))

    return render_template('post_job.html', form=form)



@jobs_bp.route('/job/<int:job_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(job_id):
    try:
        job = JobListing.query.get_or_404(job_id)
    except SQLAlchemyError as exc:
        current_app.logger.warning('Database query failed in edit(): %s', exc)
        flash('Database unavailable — could not fetch job', 'danger')
        abort(503)
    if job.user_id != current_user.id:
        abort(403)

    form = JobPostForm(obj=job)
    if form.validate_on_submit():
        job.title = form.title.data
        job.company = form.company.data
        job.location = form.location.data
        job.salary = form.salary.data if form.salary.data is not None else None
        job.description = form.description.data
        job.deadline = form.deadline.data if form.deadline.data else None
        try:
            db.session.commit()
        except SQLAlchemyError as exc:
            db.session.rollback()
            current_app.logger.error('Failed to update listing: %s', exc)
            flash('Failed to update listing — database unavailable', 'danger')
            return render_template('post_job.html', form=form, edit=True, job=job)
        flash('Job updated successfully.', 'success')
        return redirect(url_for('jobs.detail', job_id=job.id))

    return render_template('post_job.html', form=form, edit=True, job=job)


@jobs_bp.route('/job/<int:job_id>/delete', methods=['POST'])
@login_required
def delete(job_id):
    try:
        job = JobListing.query.get_or_404(job_id)
    except SQLAlchemyError as exc:
        current_app.logger.warning('Database query failed in delete(): %s', exc)
        flash('Database unavailable — could not delete job', 'danger')
        abort(503)
    if job.user_id != current_user.id:
        abort(403)

    try:
        db.session.delete(job)
        db.session.commit()
    except SQLAlchemyError as exc:
        db.session.rollback()
        current_app.logger.error('Failed to delete listing: %s', exc)
        flash('Failed to delete listing — database unavailable', 'danger')
        return redirect(url_for('jobs.detail', job_id=job.id))
    flash('Job deleted.', 'info')
    return redirect(url_for('jobs.index'))



@jobs_bp.route('/job/<int:job_id>/vote', methods=['POST'])
@login_required
def vote(job_id):
    """Handle vouch/report votes for a job post."""
    from flask import request, current_app

    try:
        job = JobListing.query.get_or_404(job_id)
    except SQLAlchemyError as exc:
        current_app.logger.warning('Database unavailable when voting: %s', exc)
        flash('Database unavailable — vote not recorded', 'danger')
        return redirect(url_for('jobs.detail', job_id=job_id))

    vote = request.form.get('vote')
    if vote not in ('vouch', 'report'):
        flash('Invalid vote type', 'danger')
        return redirect(url_for('jobs.detail', job_id=job_id))

    # Check if user has already voted on this job
    existing_vote = JobVote.query.filter_by(job_id=job_id, user_id=current_user.id).first()
    if existing_vote:
        flash('You have already voted on this job.', 'danger')
        return redirect(url_for('jobs.detail', job_id=job_id))

    # Add the vote
    new_vote = JobVote(job_id=job_id, user_id=current_user.id, vote_type=vote)
    if vote == 'vouch':
        job.vouch_count = (job.vouch_count or 0) + 1
    elif vote == 'report':
        job.report_count = (job.report_count or 0) + 1

    try:
        db.session.add(new_vote)
        db.session.commit()
        flash('Thanks for your feedback', 'success')
    except SQLAlchemyError as exc:
        db.session.rollback()
        current_app.logger.error('Failed to save vote: %s', exc)
        flash('Failed to record vote', 'danger')

    return redirect(url_for('jobs.detail', job_id=job_id))


@jobs_bp.route('/job/<int:job_id>/comment', methods=['POST'])
@login_required
def comment(job_id):
    from flask import request, current_app
    form = None
    try:
        from ..forms import CommentForm
        form = CommentForm()
    except Exception:
        pass

    try:
        job = JobListing.query.get_or_404(job_id)
    except SQLAlchemyError as exc:
        current_app.logger.warning('Database unavailable when commenting: %s', exc)
        flash('Database unavailable — comment not saved', 'danger')
        return redirect(url_for('jobs.detail', job_id=job_id))

    text = request.form.get('text') if form is None else getattr(form, 'text').data
    if not text:
        flash('Comment cannot be empty', 'danger')
        return redirect(url_for('jobs.detail', job_id=job_id))

    from ..models import Comment
    c = Comment(job_id=job.id, user_id=current_user.id, text=text)
    try:
        db.session.add(c)
        db.session.commit()
        flash('Comment added', 'success')
    except SQLAlchemyError as exc:
        db.session.rollback()
        current_app.logger.error('Failed to save comment: %s', exc)
        flash('Failed to save comment', 'danger')

    return redirect(url_for('jobs.detail', job_id=job_id))
