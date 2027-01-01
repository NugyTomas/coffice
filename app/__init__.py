from flask import Flask

from app import models  # noqa: F401
from app.cli import register_commands
from app.config import get_config
from app.errors import register_error_handlers
from app.extensions import csrf, db, login_manager, migrate
from app.routes.admin import admin_bp
from app.routes.auth import auth_bp
from app.routes.geoapify import geoapify_bp
from app.routes.main import main_bp
from app.routes.suggestions import suggestions_bp


def create_app(config_class=None):
    if config_class is None:
        config_class = get_config()

    app = Flask(__name__)
    app.config.from_object(config_class)

    if app.config["APP_ENV"] == "production" and not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY must be set in production.")

    register_error_handlers(app)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(main_bp)
    app.register_blueprint(geoapify_bp)
    app.register_blueprint(suggestions_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    register_commands(app)

    return app
