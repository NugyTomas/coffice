import requests

from app.routes.geoapify import (
    GEOCODING_NOT_CONFIGURED_ERROR,
    GEOCODING_UNAVAILABLE_ERROR,
    PLACE_ID_REQUIRED_ERROR,
)
from tests.helpers import capturing_fake_get, FakeResponse


def test_missing_api_key_returns_500(app, client):
    app.config["GEOAPIFY_API_KEY"] = None

    response = client.get("/api/geoapify/autocomplete")

    assert response.status_code == 500
    assert response.get_json() == {"error": GEOCODING_NOT_CONFIGURED_ERROR}


def test_valid_request_returns_200(app, client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, captured = capturing_fake_get(fake_data)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = client.get("/api/geoapify/autocomplete?text=coffee")

    assert response.status_code == 200
    assert response.get_json() == fake_data
    assert captured["params"] == [("text", "coffee"), ("apiKey", "test-api-key")]


def test_unknown_parameter_is_not_forwarded(app, client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, captured = capturing_fake_get(fake_data)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = client.get("/api/geoapify/autocomplete?text=abc&evil=1")

    assert response.status_code == 200
    assert captured["url"] == "https://api.geoapify.com/v1/geocode/autocomplete"
    assert captured["params"] == [("text", "abc"), ("apiKey", "test-api-key")]
    assert captured["timeout"] == 10


def test_multiple_filter_parameters_are_not_ignored(app, client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, captured = capturing_fake_get(fake_data)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = client.get(
        "/api/geoapify/autocomplete?text=coffee&filter=countrycode:cz&filter=circle:14.4378,50.0755,10000")

    assert response.status_code == 200
    assert captured["params"] == [("text", "coffee"),
                                  ("apiKey", "test-api-key"),
                                  ("filter", "countrycode:cz"),
                                  ("filter", "circle:14.4378,50.0755,10000"), ]


def test_request_timeout_returns_502(app, client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    def fake_get(*args, **kwargs):
        raise requests.Timeout

    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = client.get("/api/geoapify/autocomplete?text=coffee")

    assert response.status_code == 502
    assert response.get_json() == {"error": GEOCODING_UNAVAILABLE_ERROR}


def test_geoapify_error_returns_bad_status_code(app, client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, _ = capturing_fake_get(fake_data, 401)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    called = {"value": False}

    def fake_mark_existing_cafes(data):
        called["value"] = True
        return data

    monkeypatch.setattr("app.routes.geoapify.mark_existing_cafes", fake_mark_existing_cafes)

    response = client.get("/api/geoapify/autocomplete?text=coffee")

    assert response.status_code == 401
    assert response.get_json() == fake_data

    assert called["value"] is False
