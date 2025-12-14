import os


# TODO: перенести в конфигурационный файл
class Config:
    DEBUG = False
    PORT = 5001
    HOST = '0.0.0.0'

    LIGHT_PIN = int(os.getenv('LIGHT_PIN', 17))
    PWM_FREQUENCY = int(os.getenv('PWM_FREQUENCY', 100))

    MQTT_BROKER = 'localhost'
    MQTT_PORT = 1883
    MQTT_USERNAME = 'lamp'
    MQTT_PASSWORD = 'Lamp123'
    MQTT_TOPIC = 'lamp/status'
