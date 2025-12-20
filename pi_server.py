from app import create_app
from app.global_states_controller import load_brightness_state
from app.logger import logger
from mqtt_connector.mqtt_client import start_mqtt

app = create_app()

app.mqtt_client = start_mqtt()

initial_duty_cycle = load_brightness_state()

logger.info('Flask server started')
logger.info('Brightness value = {}', initial_duty_cycle)


if __name__ == '__main__':
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG'],
    )
