from unittest import TestCase

from app import create_app
from app.config import TestConfig
from app.extensions import db


def test_post_without_csrf_token_returns_400(tmp_path):
    class TestConfigWithCSRF(TestConfig):
        WTF_CSRF_ENABLED = True
        UPLOAD_FOLDER = str(tmp_path / "uploads")

    app = create_app(TestConfigWithCSRF)

    with app.app_context():
        db.create_all()

    client = app.test_client()

    response = client.post(
        "/api/cafe-suggestions",
        data={}
    )

    assert response.status_code == 400

    data = response.get_json()
    assert data is not None
    assert "request" in data["errors"]

    with app.app_context():
        db.drop_all()
