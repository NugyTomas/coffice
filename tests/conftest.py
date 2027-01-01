import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import User


@pytest.fixture
def app(tmp_path):
    class TestConfigWithUploads(TestConfig):
        UPLOAD_FOLDER = str(tmp_path / "uploads")

    app = create_app(TestConfigWithUploads)

    with app.app_context():
        db.create_all()

    yield app

    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def valid_suggestion():
    return {
        "cafe": {
            "external_place_id": "test-place-001",
            "name": "Test Cafe",
            "address": "Testovaci 123",
            "city": "Pilsen",
            "postal_code": "301 00",
            "latitude": 49.7280338,
            "longitude": 13.3676314,
            "website": "test.com",
            "price_level": "medium",
            "coffee_quality": "medium",
        },
        "cafe_features": {
            "wifi_quality": "unavailable",
            "power_outlets": "everywhere",
            "noise_level": "quiet",
            "seating_type": "unknown",
            "air_conditioning": "unknown",
            "typical_occupancy": "low",
            "card_payment": "yes",
            "food_options": "unavailable",
            "vegetarian_options": "unavailable",
        },
        "cafe_opening_hours": {
            "sunday": {"status": "closed", "intervals": []},
            "monday": {
                "status": "open",
                "intervals": [{"open": "07:00", "close": "20:00"}],
            },
            "tuesday": {
                "status": "open",
                "intervals": [{"open": "07:00", "close": "20:00"}],
            },
            "wednesday": {
                "status": "open",
                "intervals": [{"open": "07:00", "close": "20:00"}],
            },
            "thursday": {
                "status": "open",
                "intervals": [{"open": "07:00", "close": "20:00"}],
            },
            "friday": {
                "status": "open",
                "intervals": [{"open": "07:00", "close": "20:00"}],
            },
            "saturday": {
                "status": "open",
                "intervals": [{"open": "08:00", "close": "19:00"}],
            },
        },
        "cafe_review": {
            "rating": "5",
            "text": "Super!",
        },
    }


@pytest.fixture
def db_session(app):
    with app.app_context():
        yield db.session


@pytest.fixture(autouse=True)
def user(db_session):
    user = User(
        username="tester",
        email="tester@example.com",
        password_hash="x",
    )
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture
def logged_in_client(client, user):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(user.id)

    return client


@pytest.fixture
def admin(db_session):
    admin = User(
        username="admin",
        email="admin@example.com",
        password_hash="y",
        is_admin=True,
    )
    db_session.add(admin)
    db_session.commit()

    return admin


@pytest.fixture
def admin_client(client, admin):
    with client.session_transaction() as sess:
        sess["_user_id"] = str(admin.id)

    return client
