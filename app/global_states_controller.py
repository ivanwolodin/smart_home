import json
import os
import time

from pathlib import Path
from flask import current_app

# TODO: перенести в конфигурационный файл
# TODO: убрать принты в лог, настроить логирование
STATE_FILE = 'brightness_state.json'
DEFAULT_BRIGHTNESS = 0


def load_brightness_state() -> int:
    """
    Загружает последнее сохраненное значение яркости из файла.
    Возвращает DEFAULT_BRIGHTNESS (0), если файл не существует или поврежден.
    """
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r') as f:
                state = json.load(f)
                return state.get('duty_cycle', DEFAULT_BRIGHTNESS)
        except (IOError, json.JSONDecodeError) as e:
            print(
                f'Ошибка при чтении или декодировании {STATE_FILE}. Причина: {e}'
            )
            return DEFAULT_BRIGHTNESS
    return DEFAULT_BRIGHTNESS


def save_brightness_state(duty_cycle: int):
    """
    Сохраняет текущее значение яркости в файл.
    """
    try:
        if 0 <= duty_cycle <= 100:
            with open(STATE_FILE, 'w') as f:
                json.dump({'duty_cycle': duty_cycle}, f)
            # print(f"Состояние сохранено: {duty_cycle}%") # Можно раскомментировать для дебага
        else:
            print(
                'Предупреждение: Некорректное значение яркости для сохранения.'
            )
    except IOError as e:
        print(f'Ошибка при записи в файл состояния {STATE_FILE}. Причина: {e}')


def get_system_status():
    temp = 'N/A'
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            temp = int(f.read()) / 1000  # в градусах Цельсия
    except FileNotFoundError:
        pass

    try:
        import psutil
    except ImportError:
        return {
            'temp': temp,
            'cpu': 'N/A',
            'mem': 'N/A',
            'uptime': 'N/A',
        }
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory().percent
    uptime_seconds = time.time() - psutil.boot_time()
    uptime = time.strftime('%H:%M:%S', time.gmtime(uptime_seconds))

    return {'temp': temp, 'cpu': cpu, 'mem': mem, 'uptime': uptime}


# ===== LED MATRIX STATE =====

MATRIX_SIZE = 128


def get_matrix_state_path():
    path = Path(current_app.instance_path) / 'matrix_state.txt'
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def load_matrix_state():
    path = get_matrix_state_path()

    try:
        pixels = path.read_text(encoding='ascii').strip()

        if len(pixels) != MATRIX_SIZE:
            raise ValueError('Invalid matrix state length')

        if any(pixel not in '0123' for pixel in pixels):
            raise ValueError('Invalid matrix state values')

    except FileNotFoundError:
        pixels = '0' * MATRIX_SIZE

    except (ValueError, OSError):
        pixels = '0' * MATRIX_SIZE

    # Преобразуем строку в двумерный массив 8x16
    matrix = [
        [int(pixel) for pixel in pixels[row * 16:(row + 1) * 16]]
        for row in range(8)
    ]

    return matrix


def save_matrix_state(pixels):
    if not isinstance(pixels, str) or len(pixels) != MATRIX_SIZE:
        raise ValueError('Invalid matrix size')

    if any(pixel not in '0123' for pixel in pixels):
        raise ValueError('Invalid matrix values')

    path = get_matrix_state_path()
    temp_path = path.with_suffix('.tmp')

    # Сначала записываем временный файл, затем заменяем основной
    temp_path.write_text(pixels, encoding='ascii')
    temp_path.replace(path)