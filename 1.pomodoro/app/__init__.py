from flask import Flask

from .config import Config
from .routes.api import api_bp
from .routes.page import page_bp


def create_app(config_object: type[Config] | None = None) -> Flask:
    app = Flask(__name__, template_folder="../templates", static_folder="../static")

    app.config.from_object(config_object or Config)

    app.register_blueprint(page_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    return app
