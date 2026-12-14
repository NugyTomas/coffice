from app import create_app
from app.config import TestConfig


def test_post_without_csrf_token_returns_400(tmp_path):
    class TestConfigWithCSRF(TestConfig):
        WTF_CSRF_ENABLED = True
        UPLOAD_FOLDER = str(tmp_path / "uploads")

    app = create_app(TestConfigWithCSRF)

    client = app.test_client()

    response = client.post(
        "/api/cafe-suggestions",
        data={}
    )

    assert response.status_code == 400

    data = response.get_json()
    assert data is not None
    assert "request" in data["errors"]
