from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, DecimalField, BooleanField, RadioField, DateField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, NumberRange


class RegistrationForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    user_purpose = RadioField('I want to:', choices=[('post_job', 'Post Job'), ('write_review', 'Write Review')], default='post_job', validators=[DataRequired()])
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=255)])
    password = PasswordField('Password', validators=[DataRequired()])
    user_purpose = RadioField('I want to:', choices=[('post_job', 'Post Job'), ('write_review', 'Write Review')], default='post_job', validators=[Optional()])
    remember = BooleanField('Remember me')
    submit = SubmitField('Login')


class JobPostForm(FlaskForm):
    title = StringField('Job Title', validators=[DataRequired(), Length(max=255)])
    company = StringField('Company', validators=[DataRequired(), Length(max=255)])
    location = StringField('Location', validators=[DataRequired(), Length(max=255)])
    salary = DecimalField('Salary', validators=[Optional(), NumberRange(min=0)], places=2)
    description = TextAreaField('Job Description', validators=[DataRequired(), Length(min=10)])
    deadline = DateField('Application Deadline', validators=[Optional()], format='%Y-%m-%d')
    submit = SubmitField('Submit Listing')


class ReviewForm(FlaskForm):
    rating = DecimalField('Rating', validators=[DataRequired(), NumberRange(min=1, max=5)], places=0)
    job_title = StringField('Job Title', validators=[Optional(), Length(max=255)])
    pros = TextAreaField('Pros', validators=[Optional(), Length(max=2000)])
    cons = TextAreaField('Cons', validators=[Optional(), Length(max=2000)])
    submit = SubmitField('Post Review')


class CommentForm(FlaskForm):
    text = TextAreaField('Comment', validators=[DataRequired(), Length(min=1, max=1000)])
    submit = SubmitField('Add Comment')


class PhoneForm(FlaskForm):
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=6, max=30)])
    submit = SubmitField('Save / Send OTP')


class ConfirmOTPForm(FlaskForm):
    otp = StringField('One-time code', validators=[DataRequired(), Length(min=3, max=10)])
    submit = SubmitField('Verify')


class EmailForm(FlaskForm):
    email = StringField('New Email', validators=[DataRequired(), Email(), Length(max=255)])
    submit = SubmitField('Update Email')
