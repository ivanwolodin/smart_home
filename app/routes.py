import os
from flask import (
    Blueprint,
    render_template,
    request,
    jsonify,
    current_app,
    send_from_directory,
)
from .global_states_controller import (
    load_brightness_state,
    save_brightness_state,
    get_system_status,
    load_matrix_state,
    save_matrix_state,
)
from app.logger import logger


main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    initial_brightness = load_brightness_state()
    initial_matrix = load_matrix_state()
    pi_stats = get_system_status()

    mqtt_client = current_app.mqtt_client
    mqtt_status = mqtt_client.is_connected()

    if not mqtt_status:
        logger.error('Not connected to mqtt')

    # TODO: придумать как получать состояние лампы
    lamp_state = True  # current_app.lamp_state

    return render_template(
        'index.html',
        initial_duty_cycle=initial_brightness,
        mqtt_status=mqtt_client.is_connected(),
        lamp_status=lamp_state,
        initial_matrix=initial_matrix,
        **pi_stats,
    )


@main_bp.route('/set_brightness', methods=['POST'])
def set_brightness():
    try:
        data = request.get_json() or {}
        duty_cycle = data.get('duty_cycle')

        if duty_cycle is None or not (0 <= int(duty_cycle) <= 100):
            logger.error(
                'Failed to set brightness Invalid duty cycle (0-100 required)'
            )
            return (
                jsonify(
                    {
                        'status': 'error',
                        'message': 'Invalid duty cycle (0-100 required)',
                    }
                ),
                400,
            )

        duty_cycle = int(duty_cycle)

        mqtt_client = current_app.mqtt_client
        # payload = json.dumps({'brightness': duty_cycle})

        payload = str(duty_cycle)

        # Публикация сообщения
        mqtt_client.publish(
            topic='lapm/brightness', payload=payload, qos=1
        )
        save_brightness_state(duty_cycle)
        return jsonify({'status': 'success', 'brightness': duty_cycle})

    except Exception as e:
        logger.error(f'Brightness update error: {e}')
        return (
            jsonify({'status': 'error', 'message': 'Internal server error'}),
            500,
        )


@main_bp.route('/api/matrix', methods=['POST'])
def set_matrix():
    try:
        data = request.get_json(silent=True) or {}
        pixels = data.get('pixels')
        save_matrix_state(pixels)
        # Проверяем формат сообщения
        if not isinstance(pixels, str) or len(pixels) != 128:
            return jsonify({
                'status': 'error',
                'message': 'Expected exactly 128 pixels'
            }), 400

        # Допустимые значения: 0, 1, 2, 3
        if any(pixel not in '0123' for pixel in pixels):
            return jsonify({
                'status': 'error',
                'message': 'Invalid pixel values'
            }), 400

        mqtt_client = current_app.mqtt_client

        if not mqtt_client.is_connected():
            logger.error('Failed to publish matrix: MQTT disconnected')
            return jsonify({
                'status': 'error',
                'message': 'MQTT disconnected'
            }), 503

        # Публикуем матрицу целиком
        result = mqtt_client.publish(
            topic='home/matrix/set',
            payload=pixels,
            qos=1,
            retain=True
        )

        if result.rc != 0:
            logger.error(f'Matrix MQTT publish error: {result.rc}')
            return jsonify({
                'status': 'error',
                'message': 'MQTT publish failed'
            }), 503

        logger.info(f'LED matrix published: {pixels}')

        return jsonify({
            'status': 'success',
            'pixels': 128
        })

    except Exception as e:
        logger.error(f'Matrix update error: {e}')

        return jsonify({
            'status': 'error',
            'message': 'Internal server error'
        }), 500


@main_bp.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(current_app.root_path, 'static'),
        'favicon.ico',
        mimetype='image/vnd.microsoft.icon',
    )
