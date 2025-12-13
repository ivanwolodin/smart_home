import threading
import json
import paho.mqtt.client as mqtt
from app.config import Config

mqtt_data = {}


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print('MQTT подключен успешно')
        client.subscribe(Config.MQTT_TOPIC)
    else:
        print(f'Ошибка подключения MQTT: {rc}')


def on_message(client, userdata, msg):
    global mqtt_data
    try:
        payload = msg.payload.decode()
        mqtt_data = json.loads(payload)
    except Exception as e:
        print(f'Ошибка обработки MQTT сообщения: {e}')


def start_mqtt():
    client = mqtt.Client()
    client.username_pw_set(Config.MQTT_USERNAME, Config.MQTT_PASSWORD)
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(Config.MQTT_BROKER, Config.MQTT_PORT, 60)

    # Запускаем MQTT в отдельном потоке, чтобы не блокировать Flask
    thread = threading.Thread(target=client.loop_forever)
    thread.daemon = True
    thread.start()

    return client
