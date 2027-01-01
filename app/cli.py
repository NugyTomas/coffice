import click
from sqlalchemy import select

from app.extensions import db
from app.forms.auth import normalize_email
from app.models.user import User


def register_commands(app):
    @app.cli.command("make-admin")
    @click.argument("email")
    def make_admin(email):
        normalized_email = normalize_email(email)
        user = db.session.scalar(
            select(User).where(User.email == normalized_email),
        )

        if not user:
            raise click.ClickException(f"User with email '{normalized_email}' does not exist.")

        user.is_admin = True
        db.session.commit()

        click.echo(f"User {user.email} is now an admin.")
