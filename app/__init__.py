from flask import Flask
from .config import Config
from mqtt_connector.mqtt_client import start_mqtt

from .routes import main_bp


def create_app(config_class=Config):
    app = Flask(
        __name__, static_folder='../static', template_folder='../templates'
    )
    app.config.from_object(config_class)

    app.mqtt_client = start_mqtt()

    app.register_blueprint(main_bp)

    return app
