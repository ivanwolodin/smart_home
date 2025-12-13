import os

import atexit

from flask import Flask, render_template, request, jsonify, send_from_directory

from states import (
    load_brightness_state,
    save_brightness_state,
    get_system_status,
)
from pwm_controller import initialize_pwm_controller
from config import Config


app = Flask(__name__, static_folder='static', template_folder='templates')
app.config.from_object(Config)

initial_duty_cycle = load_brightness_state()
print(f'Приложение запущено. Начальная яркость: {initial_duty_cycle}%')


pwm_controller = initialize_pwm_controller(
    pin=app.config['LIGHT_PIN'],
    frequency=app.config['PWM_FREQUENCY'],
    initial_duty_cycle=initial_duty_cycle,
)

# Регистрируем функцию очистки GPIO, чтобы она вызывалась при завершении работы приложения
atexit.register(pwm_controller.cleanup)


@app.route('/')
def index():
    initial_duty_cycle = load_brightness_state()
    pi_param = get_system_status()
    return render_template(
        'index.html',
        initial_duty_cycle=initial_duty_cycle,
        temp=pi_param.get('temp'),
        cpu=pi_param.get('cpu'),
        mem=pi_param.get('mem'),
        uptime=pi_param.get('uptime'),
    )


@app.route('/set_brightness', methods=['POST'])
def set_brightness():
    """Обрабатывает AJAX-запрос для изменения яркости."""
    try:
        data = request.get_json()
        duty_cycle = int(data.get('duty_cycle', 0))
        if 0 <= duty_cycle <= 100:
            pwm_controller.set_brightness(duty_cycle)
            save_brightness_state(duty_cycle)
            return (
                jsonify({'status': 'success', 'brightness': duty_cycle}),
                200,
            )
        else:
            return (
                jsonify(
                    {
                        'status': 'error',
                        'message': 'Duty cycle must be between 0 and 100',
                    }
                ),
                400,
            )

    except Exception as e:
        print(f'Ошибка при обработке запроса /set_brightness: {e}')
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, 'static'),
        'favicon.ico',
        mimetype='image/vnd.microsoft.icon',
    )


@app.route("/offline")
def offline():
    return render_template("offline.html")


if __name__ == '__main__':
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG'],
    )
