import pytest
from sqlalchemy import func, select

from app.models import User
from app.services.auth import DuplicateUserError, register_user


def test_register_user_saves_user_with_hashed_password(db_session):
    user = register_user("test", "test@example.com", "test_password")

    user_db = db_session.get(User, user.id)

    assert user_db is not None
    assert user_db.username == "test"
    assert user_db.email == "test@example.com"
    assert user_db.check_password("test_password")


def test_registering_user_with_same_username_raises_duplicate_user_error(db_session):
    with pytest.raises(DuplicateUserError):
        register_user("tester", "test@example.com", "test_password")

    assert db_session.scalar(select(func.count(User.id)).select_from(User)) == 1


def test_registering_user_with_same_email_raises_duplicate_user_error(db_session):
    with pytest.raises(DuplicateUserError):
        register_user("test", "tester@example.com", "test_password")
