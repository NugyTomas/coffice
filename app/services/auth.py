from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.user import User


class DuplicateUserError(Exception):
    pass


def register_user(username, email, password):
    user = User(username=username, email=email)
    user.set_password(password)

    db.session.add(user)

    try:
        db.session.commit()

    except IntegrityError as error:
        db.session.rollback()

        raise DuplicateUserError() from error

    return user


def get_current_user_id():
    """Returns a temporary user ID until login is implemented."""
    return current_user.id
