from flask import Flask
from .config import Config
from .controller_state import LampState
from .mqtt_client import start_mqtt

from .routes import main_bp


def create_app(config_class=Config):
    app = Flask(
        __name__, static_folder='../static', template_folder='../templates'
    )
    app.config.from_object(config_class)

    # Инициализируем компоненты в контексте app
    app.lamp_state = LampState(timeout=30)

    # Допустим, клиент создается где-то в mqtt_manager.py
    app.mqtt_client = start_mqtt()

    # Регистрация маршрутов через Blueprint
    app.register_blueprint(main_bp)

    return app
