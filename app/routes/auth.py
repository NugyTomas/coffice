from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_user

from app.forms.auth import RegistrationForm
from app.services.auth import DuplicateUserError, register_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    registration_form = RegistrationForm()

    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if registration_form.validate_on_submit():
        try:
            new_user = register_user(
                registration_form.username.data,
                registration_form.email.data,
                registration_form.password.data
            )

        except DuplicateUserError:
            flash("Username or email is already taken.", "danger")
            return redirect(url_for("auth.register"))

        login_user(new_user)
        flash(f"Welcome to Coffice, {new_user.username}!", "success")
        return redirect(url_for("main.home"))

    return render_template("auth/register.html", registration_form=registration_form)
