# pwm_controller.py
try:
    import RPi.GPIO as GPIO
except:
    pass
import time


class PWMController:
    """
    Класс для управления яркостью светодиода через ШИМ на Raspberry Pi GPIO.
    """

    def __init__(
        self, pin: int, frequency: int = 100, initial_duty_cycle: int = 0
    ):
        try:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(self.pin, GPIO.OUT)
            self._current_duty_cycle = initial_duty_cycle
            self.pin = pin
            self.frequency = frequency
            self.pwm = GPIO.PWM(self.pin, self.frequency)
            self.pwm.start(self._current_duty_cycle)
            print(
                f'GPIO PWM Controller запущен на пине BCM {self.pin} с частотой {self.frequency} Гц.'
            )
        except Exception as e:
            raise IOError(
                f'Не удалось настроить GPIO. Возможно, запущено не на RPi. Ошибка: {e}'
            )

    def set_brightness(self, duty_cycle: int):
        """
        Устанавливает яркость (рабочий цикл ШИМ).

        :param duty_cycle: Рабочий цикл в процентах (0 до 100).
        """
        if 0 <= duty_cycle <= 100:
            if self.pwm:
                try:
                    self.pwm.ChangeDutyCycle(duty_cycle)
                    self._current_duty_cycle = duty_cycle
                    print(f'Установлен рабочий цикл: {duty_cycle}%')
                except Exception as e:
                    print(f'Ошибка при изменении рабочего цикла: {e}')
        else:
            print('Рабочий цикл должен быть от 0 до 100.')

    def cleanup(self):
        """Останавливает ШИМ и очищает настройки GPIO."""
        if self.pwm:
            self.pwm.stop()
            print('ШИМ остановлен.')
        GPIO.cleanup()
        print('GPIO очищено.')


class MockPWMController:
    """Заглушка для имитации контроллера ШИМ вне Raspberry Pi."""

    def __init__(self, initial_duty_cycle: int = 0):
        self.initial_duty_cycle = initial_duty_cycle

    def set_brightness(self, dc):
        print(f'[MOCK] Яркость установлена: {dc}%')

    def cleanup(self):
        print('[MOCK] Очистка завершена.')


def initialize_pwm_controller(
    pin: int, frequency: int, initial_duty_cycle: int
):
    try:
        controller = PWMController(pin, frequency, initial_duty_cycle)
        return controller
    except (IOError, ModuleNotFoundError) as e:
        print(
            f'⚠️ Внимание: Не удалось инициализировать реальный PWMController. Причина: {e}'
        )
        print('💡 Используется контроллер-заглушка (Mock).')
        return MockPWMController(initial_duty_cycle)


# Для тестирования (необязательно, можно удалить, если не нужно)
if __name__ == '__main__':
    # Предположим, что лампа подключена к GPIO 17 (BCM)
    LIGHT_PIN = 17

    controller = PWMController(LIGHT_PIN)

    print('Тестирование: увеличение яркости...')
    for dc in range(0, 101, 20):
        controller.set_brightness(dc)
        time.sleep(0.5)

    print('Тестирование: выключение...')
    controller.set_brightness(0)
    time.sleep(1)

    controller.cleanup()
