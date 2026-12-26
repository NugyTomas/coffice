import pytest

from app.forms.auth import EMAIL_REQUIRED_MESSAGE, PASSWORD_REQUIRED_MESSAGE
from app.routes.auth import INVALID_CREDENTIALS_MESSAGE, LOGGED_OUT_MESSAGE

TEST_PASSWORD = "test_password"


@pytest.fixture
def user_with_password(db_session, user):
    user.set_password(TEST_PASSWORD)
    db_session.commit()
    return user


def test_login_page_contains_form_fields_and_correct_title(client):
    response = client.get("/login")

    assert response.status_code == 200
    assert 'name="email"' in response.text
    assert 'name="password"' in response.text
    assert "Log in | Coffice" in response.text


def test_valid_login(client, user_with_password):
    response = client.post(
        "/login",
        data={
            "email": user_with_password.email,
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    with client.session_transaction() as sess:
        assert sess["_user_id"] == str(user_with_password.id)


def test_login_normalizes_email(client, user_with_password):
    response = client.post(
        "/login",
        data={
            "email": "  TEstEr@exampLe.com ",
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    with client.session_transaction() as sess:
        assert sess["_user_id"] == str(user_with_password.id)


def test_invalid_password_does_not_login_and_shows_error_message(
    client,
    user_with_password,
):
    response = client.post(
        "/login",
        data={
            "email": user_with_password.email,
            "password": "bad_password",
        },
    )

    assert response.status_code == 200
    assert INVALID_CREDENTIALS_MESSAGE in response.text

    with client.session_transaction() as sess:
        assert "_user_id" not in sess


def test_non_existent_email_does_not_login_and_shows_error_message(
    client,
    user_with_password,
):
    response = client.post(
        "/login",
        data={
            "email": "invalid_email@example.com",
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 200
    assert INVALID_CREDENTIALS_MESSAGE in response.text

    with client.session_transaction() as sess:
        assert "_user_id" not in sess


@pytest.mark.parametrize(
    "email, password, error_message", [
        pytest.param(
            "tester@example.com",
            "",
            PASSWORD_REQUIRED_MESSAGE,
            id="empty_password",
        ),
        pytest.param("", TEST_PASSWORD, EMAIL_REQUIRED_MESSAGE, id="empty_email"),
    ],
)
def test_empty_required_field_does_not_log_in_and_shows_error_message(
    client,
    user_with_password,
    email,
    password,
    error_message,
):
    response = client.post(
        "/login",
        data={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 200
    assert error_message in response.text

    with client.session_transaction() as sess:
        assert "_user_id" not in sess


def test_logged_in_user_is_redirected_from_login(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)

    response = client.get("/login")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"


def test_valid_login_redirects_to_safe_next(client, user_with_password):
    response = client.post(
        "/login?next=/suggest-cafe",
        data={
            "email": user_with_password.email,
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/suggest-cafe"

    with client.session_transaction() as sess:
        assert sess["_user_id"] == str(user_with_password.id)


@pytest.mark.parametrize(
    "next_url", [
        pytest.param("https://evil.com", id="absolute_url"),
        pytest.param("//evil.com", id="protocol_relative"),
        pytest.param("/\\evil.com", id="backslash"),
    ],
)
def test_dangerous_next_url_is_redirected_to_home(client, user_with_password, next_url):
    response = client.post(
        f"/login?next={next_url}",
        data={
            "email": user_with_password.email,
            "password": TEST_PASSWORD,
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    with client.session_transaction() as sess:
        assert sess["_user_id"] == str(user_with_password.id)


def test_logout_redirects_to_home_and_user_is_logged_out(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)

    response = client.post("/logout")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"

    with client.session_transaction() as sess:
        assert "_user_id" not in sess


def test_successful_logout_flashes_logged_out_message(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)

    response = client.post("/logout", follow_redirects=True)

    assert response.status_code == 200
    assert LOGGED_OUT_MESSAGE in response.text


def test_get_logout_returns_405(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)

    response = client.get("/logout")

    assert response.status_code == 405

    with client.session_transaction() as sess:
        assert sess["_user_id"] == str(user.id)


def test_logged_out_user_sees_login_and_register_in_navbar(client):
    response = client.get("/")

    assert response.status_code == 200
    assert 'href="/login"' in response.text
    assert 'href="/register"' in response.text
    assert "Log out" not in response.text


def test_logged_in_user_sees_his_name_and_logout_in_navbar(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)

    response = client.get("/")

    assert response.status_code == 200
    assert f'<span class="navbar-text">{user.username}</span>' in response.text
    assert "Log out" in response.text
    assert 'href="/login"' not in response.text
