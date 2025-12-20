import threading
from datetime import datetime, timedelta
from typing import Optional


class LampState:
    """Описывает состояние подключения внешней лампы."""

    def __init__(self, timeout: int = 30):
        self._last_seen: Optional[datetime] = None
        self._lock = threading.Lock()
        self.timeout = timeout

    def update(self) -> None:
        with self._lock:
            self._last_seen = datetime.now()

    @property
    def is_online(self) -> bool:
        with self._lock:
            if self._last_seen is None:
                return False
            return datetime.now() - self._last_seen < timedelta(
                seconds=self.timeout
            )
