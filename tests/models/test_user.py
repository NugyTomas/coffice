from app.models.user import load_user, User


def test_password_changes_after_hashing():
    user = User(username="test", email="test@example.com")
    password = "test_password_123"

    user.set_password(password)

    assert password not in user.password_hash


def test_check_password_returns_true_for_correct_password():
    user = User(username="test", email="test@example.com")
    password = "test_password_123"

    user.set_password(password)

    assert user.check_password(password) is True


def test_check_password_returns_false_for_wrong_password():
    user = User(username="test", email="test@example.com")
    password = "test_password_123"

    user.set_password(password)

    assert user.check_password("test_password_456") is False


def test_same_password_produces_different_hashes():
    user_1 = User(username="test1", email="test1@example.com")
    user_2 = User(username="test2", email="test2@example.com")

    password = "test_password_123"

    user_1.set_password(password)
    user_2.set_password(password)

    assert user_1.password_hash != user_2.password_hash


def test_load_user_returns_existing_user(user):
    logged_user = load_user(str(user.id))

    assert logged_user is not None
    assert logged_user.username == "tester"
    assert logged_user.email == "tester@example.com"


def test_load_user_returns_none_for_nonexistent_user():
    assert load_user("999") is None
