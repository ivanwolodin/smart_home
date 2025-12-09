import os


class Config:
    DEBUG = True
    PORT = 5001
    HOST = '0.0.0.0'

    LIGHT_PIN = int(os.getenv('LIGHT_PIN', 17))
    PWM_FREQUENCY = int(os.getenv('PWM_FREQUENCY', 100))
