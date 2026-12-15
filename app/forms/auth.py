from flask_wtf import FlaskForm
from wtforms import EmailField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp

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


class RegistrationForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[DataRequired(message=USERNAME_REQUIRED_MESSAGE),
                    Length(min=3, max=30, message=USERNAME_LENGTH_MESSAGE),
                    Regexp(USERNAME_REGEX, message=USERNAME_REGEX_MESSAGE)
                    ])

    email = EmailField(
        "Email",
        validators=[
            DataRequired(message=EMAIL_REQUIRED_MESSAGE),
            Length(max=100, message=EMAIL_LENGTH_MESSAGE),
            Email(message=EMAIL_VALID_MESSAGE)
        ])

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message=PASSWORD_REQUIRED_MESSAGE),
            Length(min=8, max=128, message=PASSWORD_LENGTH_MESSAGE),
        ])

    confirm_password = PasswordField(
        "Confirm password",
        validators=[
            EqualTo("password", message=CONFIRM_PASSWORD_MESSAGE)
        ]
    )

    submit = SubmitField("Create account")
