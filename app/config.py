import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///coffice.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    GEOAPIFY_API_KEY = os.environ.get("GEOAPIFY_API_KEY")

    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", str(BASE_DIR / "static" / "uploads"))
    MAX_CONTENT_LENGTH = 32 * 1024 * 1024

    CHECK_EMAIL_DELIVERABILITY = True


class DevelopmentConfig(Config):
    APP_ENV = "development"
    DEBUG = True
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key")


class TestConfig(Config):
    APP_ENV = "testing"
    TESTING = True
    SECRET_KEY = "test_key"
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    CHECK_EMAIL_DELIVERABILITY = False


class ProductionConfig(Config):
    APP_ENV = "production"
    DEBUG = False
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = "Lax"


ENV_CONFIGS = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}


def get_config():
    app_env = os.environ.get("APP_ENV", "development")

    if app_env not in ENV_CONFIGS:
        raise ValueError(f"Unknown APP_ENV '{app_env}'. Use one of: {', '.join(ENV_CONFIGS)}.")

    return ENV_CONFIGS[app_env]
