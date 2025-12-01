from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from ..forms import RegistrationForm, LoginForm
from ..models import User
from .. import db, bcrypt
from ..forms import PhoneForm, ConfirmOTPForm
from ..verification import MockAadhaarAdapter
from datetime import datetime, timedelta

auth_bp = Blueprint('auth', __name__, url_prefix='')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('jobs.index'))

    form = RegistrationForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data.lower()).first()
        if existing:
            flash('An account with that email already exists.', 'danger')
            return render_template('login.html', form=form)

        user = User(email=form.email.data.lower())
        user.set_password(form.password.data, bcrypt)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash('Registration successful — you are now logged in.', 'success')
        return redirect(url_for('jobs.index'))

    return render_template('login.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('jobs.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.check_password(form.password.data, bcrypt):
            login_user(user, remember=form.remember.data)
            flash('Logged in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('jobs.index'))

        flash('Invalid email or password', 'danger')

    return render_template('login.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('jobs.index'))


@auth_bp.route('/account', methods=['GET', 'POST'])
@login_required
def account():
    user = User.query.get(current_user.id)
    phone_form = PhoneForm()
    otp_form = ConfirmOTPForm()
    return render_template('account.html', user=user, phone_form=phone_form, otp_form=otp_form)


@auth_bp.route('/account/send-otp', methods=['POST'])
@login_required
def send_otp():
    form = PhoneForm()
    if form.validate_on_submit():
        user = User.query.get(current_user.id)
        user.phone_number = form.phone.data.strip()
        # generate OTP (demo) and store short-lived
        import secrets
        otp = secrets.choice('0123456789') + secrets.choice('0123456789') + secrets.choice('0123456789')
        user.phone_otp = otp
        user.phone_otp_expires_at = datetime.utcnow() + timedelta(minutes=5)
        db.session.commit()

        # NOTE: In production you would send OTP by SMS through a secure provider
        flash(f'OTP generated for demo: {otp} (do not rely on in production)', 'info')
    else:
        flash('Invalid phone input', 'danger')
    return redirect(url_for('auth.account'))


@auth_bp.route('/account/confirm-otp', methods=['POST'])
@login_required
def confirm_otp():
    form = ConfirmOTPForm()
    if form.validate_on_submit():
        user = User.query.get(current_user.id)
        now = datetime.utcnow()
        if not user.phone_otp or not user.phone_otp_expires_at or user.phone_otp_expires_at < now:
            flash('OTP expired or not found', 'danger')
            return redirect(url_for('auth.account'))
        if form.otp.data.strip() != (user.phone_otp or '').strip():
            flash('Invalid code', 'danger')
            return redirect(url_for('auth.account'))

        user.phone_verified = True
        user.phone_verified_at = now
        # clear otp
        user.phone_otp = None
        user.phone_otp_expires_at = None
        db.session.commit()
        flash('Phone successfully verified', 'success')
        return redirect(url_for('auth.account'))

    flash('Invalid request', 'danger')
    return redirect(url_for('auth.account'))


@auth_bp.route('/account/verify-aadhaar', methods=['POST'])
@login_required
def verify_aadhaar():
    """Trigger an Aadhaar-backed phone match using an authorized adapter.

    IMPORTANT: This route does NOT request, accept, or store Aadhaar numbers. It calls a verification adapter
    which performs the check through an authorized channel and returns only a boolean result.
    """
    user = User.query.get(current_user.id)
    if not user.phone_verified:
        flash('Phone must be verified first', 'danger')
        return redirect(url_for('auth.account'))

    # For demo use the mock adapter; in production replace with legal provider adapter
    adapter = MockAadhaarAdapter()
    result = adapter.verify_aadhaar_phone_match(user_identifier=user.email, phone_number=user.phone_number)
    if result.get('match'):
        user.aadhaar_phone_verified = True
        user.aadhaar_phone_verified_at = datetime.utcnow()
        db.session.commit()
        flash('Phone confirmed against Aadhaar record (mock) — verified', 'success')
    else:
        user.aadhaar_phone_verified = False
        user.aadhaar_phone_verified_at = datetime.utcnow()
        db.session.commit()
        flash('Phone did NOT match Aadhaar record (mock). If you believe this is incorrect, use a verified flow or contact support.', 'danger')

    return redirect(url_for('auth.account'))
