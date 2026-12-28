from flask import Flask
import pytest

from app import create_app
from app.config import get_config, ProductionConfig, DevelopmentConfig


def test_production_requires_secret_key(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", None)

    with pytest.raises(RuntimeError):
        create_app(ProductionConfig)


def test_production_works_with_secret_key(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "test_key")

    app = create_app(ProductionConfig)

    assert isinstance(app, Flask)


def test_get_config_raises_value_error_for_unknown_app_env(monkeypatch):
    monkeypatch.setenv("APP_ENV", "foo")
    with pytest.raises(ValueError):
        get_config()


def test_get_config_without_app_env_returns_development_config(monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)

    assert get_config() is DevelopmentConfig


def test_production_session_cookie_is_hardened():
    assert ProductionConfig.SESSION_COOKIE_SECURE is True
    assert ProductionConfig.SESSION_COOKIE_SAMESITE == "Lax"


def test_development_session_cookie_is_not_secure():
    assert not getattr(DevelopmentConfig, "SESSION_COOKIE_SECURE", False)
