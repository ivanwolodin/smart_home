import json
import os
import time

# Имя файла, в котором хранится последнее значение яркости
STATE_FILE = 'brightness_state.json'
# Яркость по умолчанию, если файл не найден или пуст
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
                # Проверяем, что значение корректно, и возвращаем его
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

    # Температура процессора (для Raspberry Pi)
    temp = 'N/A'
    try:
        with open('/sys/class/thermal/thermal_zone0/temp', 'r') as f:
            temp = int(f.read()) / 1000  # в градусах Цельсия
    except FileNotFoundError:
        pass

    # Загрузка CPU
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
