from flask import Blueprint, render_template

from app.forms.auth import RegistrationForm

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    registration_form = RegistrationForm()

    return render_template("auth/register.html", registration_form=registration_form)
