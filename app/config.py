import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent


class Config:
    GEOAPIFY_API_KEY = os.environ.get("GEOAPIFY_API_KEY")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///coffice.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    CHECK_EMAIL_DELIVERABILITY = True
    MAX_CONTENT_LENGTH = 32 * 1024 * 1024

    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", str(BASE_DIR / "static" / "uploads"))


class DevelopmentConfig(Config):
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key")
    DEBUG = True
    APP_ENV = "development"


class TestConfig(Config):
    SECRET_KEY = "test_key"
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    CHECK_EMAIL_DELIVERABILITY = False
    APP_ENV = "testing"


class ProductionConfig(Config):
    SECRET_KEY = os.environ.get("SECRET_KEY")
    DEBUG = False
    APP_ENV = "production"


ENV_CONFIGS = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}


def get_config():
    app_env = os.environ.get("APP_ENV", "development")

    if app_env not in ENV_CONFIGS:
        raise ValueError(f"Unknown APP_ENV '{app_env}'. Use one of: {', '.join(ENV_CONFIGS)}.")

    return ENV_CONFIGS[app_env]
