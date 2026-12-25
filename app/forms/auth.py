from flask_wtf import FlaskForm
from sqlalchemy import func, select
from wtforms import EmailField, PasswordField, StringField, SubmitField, ValidationError
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp

from app.extensions import db
from app.models.user import User

USERNAME_REGEX = r"^[a-zA-Z0-9_]+$"
USERNAME_REQUIRED_MESSAGE = "Username is required."
USERNAME_LENGTH_MESSAGE = "Username must be between 3 and 30 characters long."
USERNAME_REGEX_MESSAGE = "Username can only contain letters, numbers, and underscores."

EMAIL_REQUIRED_MESSAGE = "Email is required."
EMAIL_LENGTH_MESSAGE = "Email cannot exceed 100 characters."
EMAIL_VALID_MESSAGE = "Please enter a valid email address."

PASSWORD_REQUIRED_MESSAGE = "Password is required."
PASSWORD_LENGTH_MESSAGE = "Password must be between 8 and 128 characters."

CONFIRM_PASSWORD_MESSAGE = "Passwords must match."

USERNAME_ALREADY_TAKEN_MESSAGE = "This username is already taken."
EMAIL_ALREADY_TAKEN_MESSAGE = "This email is already taken."


def normalize_email(value):
    return value.strip().lower() if isinstance(value, str) else value


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message=USERNAME_REQUIRED_MESSAGE),
            Length(min=3, max=30, message=USERNAME_LENGTH_MESSAGE),
            Regexp(USERNAME_REGEX, message=USERNAME_REGEX_MESSAGE),
        ],
    )

    email = EmailField(
        "Email",
        validators=[
            DataRequired(message=EMAIL_REQUIRED_MESSAGE),
            Length(max=100, message=EMAIL_LENGTH_MESSAGE),
            Email(message=EMAIL_VALID_MESSAGE),
        ],
        filters=[normalize_email],
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message=PASSWORD_REQUIRED_MESSAGE),
            Length(min=8, max=128, message=PASSWORD_LENGTH_MESSAGE),
        ],
    )

    confirm_password = PasswordField(
        "Confirm password",
        validators=[EqualTo("password", message=CONFIRM_PASSWORD_MESSAGE)],
    )

    submit = SubmitField("Create account")

    def validate_username(self, field):
        existing_user = db.session.scalar(
            select(User).where(func.lower(User.username) == field.data.lower())
        )

        if existing_user:
            raise ValidationError(USERNAME_ALREADY_TAKEN_MESSAGE)

    def validate_email(self, field):
        existing_user = db.session.scalar(
            select(User).where(func.lower(User.email) == field.data.lower())
        )

        if existing_user:
            raise ValidationError(EMAIL_ALREADY_TAKEN_MESSAGE)


class LoginForm(FlaskForm):
    email = EmailField(
        "Email",
        validators=[
            DataRequired(message=EMAIL_REQUIRED_MESSAGE),
            Email(message=EMAIL_VALID_MESSAGE),
        ],
        filters=[normalize_email],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message=PASSWORD_REQUIRED_MESSAGE),
        ],
    )

    submit = SubmitField("Log in")
