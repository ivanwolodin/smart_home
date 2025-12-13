# app/__init__.py

from flask import Flask
from .config import Config


def create_app(config_class=Config):
    """Фабричная функция для создания экземпляра Flask."""
    app = Flask(
        __name__, static_folder='../static', template_folder='../templates'
    )
    app.config.from_object(config_class)

    # 1. Регистрация маршрутов
    from .routes import setup_routes

    setup_routes(app)

    # 2. Здесь можно инициализировать другие расширения, такие как базы данных, логирование и т.д.

    # 3. Запуск MQTT (запуск его здесь или в run.py зависит от его реализации)
    # Если start_mqtt не зависит от app, его можно оставить в run.py

    return app
