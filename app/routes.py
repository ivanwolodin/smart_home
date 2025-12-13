from flask import (
    render_template,
    request,
    jsonify,
    current_app,
    json,
    send_from_directory,
)
import os

from .states import (
    load_brightness_state,
    save_brightness_state,
    get_system_status,
)


def setup_routes(app):
    @app.route('/')
    def index():
        initial_duty_cycle = load_brightness_state()
        pi_param = get_system_status()
        mqtt_client = current_app.mqtt_client
        print(mqtt_client)
        mqtt_status = True
        lamp_status = False
        return render_template(
            'index.html',
            initial_duty_cycle=initial_duty_cycle,
            temp=pi_param.get('temp'),
            cpu=pi_param.get('cpu'),
            mem=pi_param.get('mem'),
            uptime=pi_param.get('uptime'),
            mqtt_status=mqtt_status,
            lamp_status=lamp_status,
        )

    @app.route('/set_brightness', methods=['POST'])
    def set_brightness():
        """Обрабатывает AJAX-запрос для изменения яркости."""
        try:
            data = request.get_json()
            duty_cycle = int(data.get('duty_cycle', 0))

            # Логика проверки и сохранения
            if 0 <= duty_cycle <= 100:
                mqtt_client = current_app.mqtt_client
                # payload = json.dumps({'brightness': duty_cycle})

                payload = str(duty_cycle)

                # Публикация сообщения
                mqtt_client.publish(
                    topic='lapm/brightness', payload=payload, qos=1
                )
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
            # current_app.logger.error...
            print(f'Ошибка при обработке запроса /set_brightness: {e}')
            return jsonify({'status': 'error', 'message': str(e)}), 500

    # Маршрут для favicon.ico
    @app.route('/favicon.ico')
    def favicon():
        return send_from_directory(
            os.path.join(app.root_path, 'static'),
            'favicon.ico',
            mimetype='image/vnd.microsoft.icon',
        )

    @app.route('/offline')
    def offline():
        return render_template('offline.html')
