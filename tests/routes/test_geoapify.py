import pytest
import requests

from app.routes.auth import LOGIN_REQUIRED_MESSAGE
from app.routes.geoapify import (
    GEOCODING_NOT_CONFIGURED_ERROR,
    GEOCODING_UNAVAILABLE_ERROR,
    PLACE_ID_REQUIRED_ERROR,
)
from tests.helpers import capturing_fake_get, FakeResponse


# =================== AUTOCOMPLETE ===================


def test_missing_api_key_returns_500(app, logged_in_client):
    app.config["GEOAPIFY_API_KEY"] = None

    response = logged_in_client.get("/api/geoapify/autocomplete")

    assert response.status_code == 500
    assert response.get_json() == {"error": GEOCODING_NOT_CONFIGURED_ERROR}


def test_autocomplete_returns_results_on_success(app, logged_in_client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, captured = capturing_fake_get(fake_data)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = logged_in_client.get("/api/geoapify/autocomplete?text=coffee")

    assert response.status_code == 200
    assert response.get_json() == fake_data
    assert captured["params"] == [("text", "coffee"), ("apiKey", "test-api-key")]


def test_unknown_parameter_is_not_forwarded(app, logged_in_client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, captured = capturing_fake_get(fake_data)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = logged_in_client.get("/api/geoapify/autocomplete?text=abc&evil=1")

    assert response.status_code == 200
    assert captured["url"] == "https://api.geoapify.com/v1/geocode/autocomplete"
    assert captured["params"] == [("text", "abc"), ("apiKey", "test-api-key")]
    assert captured["timeout"] == 10


def test_multiple_filter_parameters_are_forwarded(app, logged_in_client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, captured = capturing_fake_get(fake_data)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = logged_in_client.get(
        "/api/geoapify/autocomplete?text=coffee&filter=countrycode:cz&filter=circle"
        ":14.4378,50.0755,10000",
    )

    assert response.status_code == 200
    assert captured["params"] == [
        ("text", "coffee"),
        ("apiKey", "test-api-key"),
        ("filter", "countrycode:cz"),
        ("filter", "circle:14.4378,50.0755,10000"),
    ]


def test_request_timeout_returns_502(app, logged_in_client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    def fake_get(*args, **kwargs):
        raise requests.Timeout

    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = logged_in_client.get("/api/geoapify/autocomplete?text=coffee")

    assert response.status_code == 502
    assert response.get_json() == {"error": GEOCODING_UNAVAILABLE_ERROR}


def test_geoapify_error_status_is_forwarded(app, logged_in_client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {"results": []}
    fake_get, _ = capturing_fake_get(fake_data, 401)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    called = {"value": False}

    def fake_mark_existing_cafes(data):
        called["value"] = True
        return data

    monkeypatch.setattr(
        "app.routes.geoapify.mark_existing_cafes",
        fake_mark_existing_cafes,
    )

    response = logged_in_client.get("/api/geoapify/autocomplete?text=coffee")

    assert response.status_code == 401
    assert response.get_json() == fake_data

    assert called["value"] is False


@pytest.mark.parametrize(
    "url",
    [
        pytest.param("/api/geoapify/autocomplete?text=coffee", id="autocomplete"),
        pytest.param("/api/geoapify/place-details?id=test-place", id="place_details"),
    ],
)
def test_logged_out_user_cannot_use_geoapify(app, client, monkeypatch, url):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_get, captured = capturing_fake_get({"results": []})
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = client.get(url)

    assert response.status_code == 401
    assert response.get_json()["errors"]["auth"] == LOGIN_REQUIRED_MESSAGE
    assert captured == {}


# =================== PLACE DETAILS ===================
def test_place_details_missing_api_key_returns_500(app, logged_in_client):
    app.config["GEOAPIFY_API_KEY"] = None

    response = logged_in_client.get("/api/geoapify/place-details")

    assert response.status_code == 500
    assert response.get_json() == {"error": GEOCODING_NOT_CONFIGURED_ERROR}


@pytest.mark.parametrize(
    "url",
    [
        "/api/geoapify/place-details",
        "/api/geoapify/place-details?id=%20",
    ],
)
def test_place_details_missing_id(app, logged_in_client, url):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    response = logged_in_client.get(url)

    assert response.status_code == 400
    assert response.get_json() == {"error": PLACE_ID_REQUIRED_ERROR}


def test_place_details_returns_features_on_success(app, logged_in_client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    fake_data = {
        "features": [
            {
                "properties": {
                    "name": "Test Cafe",
                },
            },
        ],
    }
    fake_get, captured = capturing_fake_get(fake_data)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)
    response = logged_in_client.get("/api/geoapify/place-details?id=20")

    assert response.status_code == 200
    assert captured["url"] == "https://api.geoapify.com/v2/place-details"
    assert captured["params"] == {"id": "20", "apiKey": "test-api-key"}
    assert response.get_json() == fake_data


def test_place_details_request_timeout_returns_502(app, logged_in_client, monkeypatch):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"

    def fake_get(*args, **kwargs):
        raise requests.Timeout

    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = logged_in_client.get("/api/geoapify/place-details?id=20")

    assert response.status_code == 502
    assert response.get_json() == {"error": GEOCODING_UNAVAILABLE_ERROR}


def test_place_details_geoapify_error_status_is_forwarded(
    app,
    logged_in_client,
    monkeypatch,
):
    app.config["GEOAPIFY_API_KEY"] = "test-api-key"
    fake_data = {"message": "Not found"}

    fake_get, _ = capturing_fake_get(fake_data, 404)
    monkeypatch.setattr("app.routes.geoapify.requests.get", fake_get)

    response = logged_in_client.get("/api/geoapify/place-details?id=20")

    assert response.status_code == 404
    assert response.get_json() == fake_data
