# run.py

from app import create_app
from app.states import load_brightness_state
from app.mqtt_client import start_mqtt

# Создаем приложение
app = create_app()

app.mqtt_client = start_mqtt()

initial_duty_cycle = load_brightness_state()
print(f'Приложение запущено. Начальная яркость: {initial_duty_cycle}%')


if __name__ == '__main__':
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG'],
    )
