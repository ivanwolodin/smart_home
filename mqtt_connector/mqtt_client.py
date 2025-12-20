import threading
import time
import json
import paho.mqtt.client as mqtt

from app.config import Config
from app.logger import logger

mqtt_data = {}


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logger.info('MQTT подключен успешно')
        client.subscribe(Config.MQTT_TOPIC)
    else:
        logger.error(f'Ошибка подключения MQTT: {rc}')


def on_message(client, userdata, msg):
    global mqtt_data
    try:
        payload = msg.payload.decode()
        mqtt_data = json.loads(payload)
    except Exception as e:
        logger.error(f'Ошибка обработки MQTT сообщения: {e}')


def on_publish(client, userdata, mid):
    logger.info(f'Сообщение с ID {mid} успешно доставлено на брокер')


def start_mqtt():
    client = mqtt.Client()
    client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_publish = on_publish   # Добавьте для логов

    # client.connect_async не блокирует поток, если брокер временно недоступен
    client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)

    # loop_start() сам создает фоновый поток, threading.Thread не нужен!
    client.loop_start()

    return client
