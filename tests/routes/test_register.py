import pytest
from sqlalchemy import func, select

from app.forms.auth import (
    CONFIRM_PASSWORD_MESSAGE,
    EMAIL_ALREADY_TAKEN_MESSAGE,
    EMAIL_LENGTH_MESSAGE,
    EMAIL_REQUIRED_MESSAGE,
    EMAIL_VALID_MESSAGE,
    PASSWORD_LENGTH_MESSAGE,
    PASSWORD_REQUIRED_MESSAGE,
    USERNAME_ALREADY_TAKEN_MESSAGE,
    USERNAME_LENGTH_MESSAGE,
    USERNAME_REGEX_MESSAGE,
    USERNAME_REQUIRED_MESSAGE,
)
from app.models.user import User
from app.routes.auth import USERNAME_OR_EMAIL_ALREADY_TAKEN_MESSAGE
from app.services.auth import DuplicateUserError

USERNAME_TOO_SHORT = 2 * "a"
USERNAME_TOO_LONG = 31 * "a"

EMAIL_TOO_LONG = 101 * "a"

PASSWORD_TOO_SHORT = 7 * "a"
PASSWORD_TOO_LONG = 129 * "a"


def valid_registration_data():
    return {
        "username": "test123",
        "email": " TEST@exaMPLE.COM ",
        "password": "test_password",
        "confirm_password": "test_password",
    }


@pytest.mark.parametrize(
    "expected_element",
    [
        'name="username"',
        'name="email"',
        'name="password"',
        'name="confirm_password"',
    ],
)
def test_register_page_contains_form_fields(client, expected_element):
    response = client.get("/register")

    assert response.status_code == 200
    assert expected_element in response.text


def test_register_page_contains_correct_title(client):
    response = client.get("/register")

    assert response.status_code == 200
    assert "Register | Coffice" in response.text


def test_valid_registration(client, db_session):
    response = client.post("/register", data=valid_registration_data())

    assert response.status_code == 302

    new_user = db_session.scalar(select(User).where(User.username == "test123"))
    assert new_user.email == "test@example.com"


def test_registration_cannot_set_is_admin(client, db_session):
    response = client.post("/register", data={**valid_registration_data(), "is_admin": "true"})

    assert response.status_code == 302

    new_user = db_session.scalar(select(User).where(User.username == "test123"))
    assert new_user.is_admin == False


def test_after_valid_registration_user_is_logged(client, db_session):
    response = client.post("/register", data=valid_registration_data())

    assert response.status_code == 302

    new_user = db_session.scalar(select(User).where(User.username == "test123"))

    with client.session_transaction() as sess:
        assert sess["_user_id"] == str(new_user.id)


@pytest.mark.parametrize(
    ("data", "expected_error"),
    [
        ({**valid_registration_data(), "username": ""}, USERNAME_REQUIRED_MESSAGE),
        ({**valid_registration_data(), "username": USERNAME_TOO_SHORT}, USERNAME_LENGTH_MESSAGE),
        ({**valid_registration_data(), "username": USERNAME_TOO_LONG}, USERNAME_LENGTH_MESSAGE),
        ({**valid_registration_data(), "username": "tom@s"}, USERNAME_REGEX_MESSAGE),
        ({**valid_registration_data(), "email": ""}, EMAIL_REQUIRED_MESSAGE),
        ({**valid_registration_data(), "email": "not_an_email"}, EMAIL_VALID_MESSAGE),
        ({**valid_registration_data(), "email": EMAIL_TOO_LONG}, EMAIL_LENGTH_MESSAGE),
        (
            {**valid_registration_data(), "password": "", "confirm_password": ""},
            PASSWORD_REQUIRED_MESSAGE,
        ),
        ({**valid_registration_data(), "password": PASSWORD_TOO_SHORT}, PASSWORD_LENGTH_MESSAGE),
        ({**valid_registration_data(), "password": PASSWORD_TOO_LONG}, PASSWORD_LENGTH_MESSAGE),
        (
            {**valid_registration_data(), "confirm_password": "not_matching"},
            CONFIRM_PASSWORD_MESSAGE,
        ),
    ],
    ids=[
        "empty_username",
        "username_too_short",
        "username_too_long",
        "username_invalid_chars",
        "empty_email",
        "invalid_email_format",
        "email_too_long",
        "empty_password",
        "password_too_short",
        "password_too_long",
        "password_mismatch",
    ],
)
def test_invalid_registration_returns_expected_error(client, data, expected_error, db_session):
    response = client.post("/register", data=data)

    assert response.status_code == 200
    assert expected_error in response.text
    assert db_session.scalar(select(func.count(User.id))) == 1


def test_duplicate_username_case_insensitive_is_not_registered(client, db_session):
    user_with_duplicated_username_with_diff_letter_case = {
        "username": "tESter",
        "email": "TEST@exaMPLE123.COM",
        "password": "test_password",
        "confirm_password": "test_password",
    }
    response = client.post("/register", data=user_with_duplicated_username_with_diff_letter_case)

    assert response.status_code == 200
    assert USERNAME_ALREADY_TAKEN_MESSAGE in response.text
    assert db_session.scalar(select(func.count(User.id))) == 1


def test_duplicate_email_case_insensitive_is_not_registered(client, db_session):
    user_with_duplicated_email_with_diff_letter_case = {
        "username": "tester123",
        "email": "TeSTEr@exaMPLe.COM",
        "password": "test_password",
        "confirm_password": "test_password",
    }
    response = client.post("/register", data=user_with_duplicated_email_with_diff_letter_case)

    assert response.status_code == 200
    assert EMAIL_ALREADY_TAKEN_MESSAGE in response.text
    assert db_session.scalar(select(func.count(User.id))) == 1


def test_authenticated_user_redirected_from_register(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)

    response = client.get("/register")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_valid_registration_redirects_and_shows_welcome_flash_message(client, db_session):
    response = client.post("/register", data=valid_registration_data(), follow_redirects=True)
    assert response.status_code == 200

    new_user = db_session.scalar(select(User).where(User.username == "test123"))
    assert f"Welcome to Coffice, {new_user.username}!" in response.text


def test_duplicate_user_error_on_register_shows_flash_and_does_not_login(
    client, db_session, monkeypatch
):
    def raise_duplicate_user_error(*args, **kwargs):
        raise DuplicateUserError()

    monkeypatch.setattr("app.routes.auth.register_user", raise_duplicate_user_error)

    response = client.post("/register", data=valid_registration_data())

    with client.session_transaction() as sess:
        assert "_user_id" not in sess

    assert response.status_code == 200
    assert USERNAME_OR_EMAIL_ALREADY_TAKEN_MESSAGE in response.text
    assert 'value="test123"' in response.text
