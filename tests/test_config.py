from flask import Flask
import pytest

from app import create_app

from app.config import ProductionConfig


def test_production_requires_secret_key(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", None)

    with pytest.raises(RuntimeError):
        create_app(ProductionConfig)


def test_production_works_with_secret_key(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "test_key")

    app = create_app(ProductionConfig)

    assert isinstance(app, Flask)
