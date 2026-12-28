from urllib.parse import urlsplit

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_user, login_required, logout_user
from sqlalchemy import select

from app.errors import wants_json
from app.extensions import db, login_manager
from app.forms.auth import RegistrationForm, LoginForm
from app.models.user import User
from app.services.auth import DuplicateUserError, register_user

INVALID_CREDENTIALS_MESSAGE = "Invalid email or password."
LOGGED_OUT_MESSAGE = "You have been logged out."
USERNAME_OR_EMAIL_ALREADY_TAKEN_MESSAGE = "Username or email is already taken."
LOGIN_REQUIRED_MESSAGE = "Please log in to continue."

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    registration_form = RegistrationForm()

    if registration_form.validate_on_submit():
        try:
            new_user = register_user(
                registration_form.username.data,
                registration_form.email.data,
                registration_form.password.data,
            )

        except DuplicateUserError:
            flash(USERNAME_OR_EMAIL_ALREADY_TAKEN_MESSAGE, "danger")

        else:
            login_user(new_user)
            flash(f"Welcome to Coffice, {new_user.username}!", "success")
            return redirect(url_for("main.home"))

    return render_template("auth/register.html", registration_form=registration_form)


def is_safe_redirect_url(target):
    if (
            not target
            or not target.startswith("/")
            or target.startswith("//")
            or "\\" in target
    ):
        return False

    parsed = urlsplit(target)
    return not parsed.scheme and not parsed.netloc


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    login_form = LoginForm()

    if login_form.validate_on_submit():
        user = db.session.scalar(
            select(User).where(User.email == login_form.email.data),
        )
        if user is not None and user.check_password(login_form.password.data):
            login_user(user)
            flash(f"Welcome back, {user.username}!", "success")
            next_url = request.args.get("next")
            if is_safe_redirect_url(next_url):
                return redirect(next_url)

            return redirect(url_for("main.home"))

        flash(INVALID_CREDENTIALS_MESSAGE, "danger")

    return render_template("auth/login.html", login_form=login_form)


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash(LOGGED_OUT_MESSAGE, "info")
    return redirect(url_for("main.home"))


@login_manager.unauthorized_handler
def unauthorized():
    if wants_json():
        return jsonify({
            "success": False,
            "errors": {"auth": LOGIN_REQUIRED_MESSAGE},
        }), 401

    flash(LOGIN_REQUIRED_MESSAGE, "info")

    if request.method == "GET":
        return redirect(url_for("auth.login", next=request.path))
    return redirect(url_for("auth.login"))
