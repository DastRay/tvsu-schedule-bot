"""
Утилиты для работы с московским временем.
"""
import logging

import pytz
from datetime import datetime, UTC
from typing import Optional

MOSCOW_TZ = pytz.timezone('Europe/Moscow')


class MoscowTimeFormatter(logging.Formatter):
    """
    Форматтер логов с московским временем.
    """

    def converter(self, timestamp):
        """
        Переопределяем converter для правильной конвертации timestamp.
        Используется базовым классом Formatter.

        Параметры:
            timestamp: Unix timestamp

        Возвращает:
            datetime: datetime в московском часовом поясе
        """
        return datetime.fromtimestamp(timestamp, tz=UTC).astimezone(MOSCOW_TZ)

    def formatTime(self, record, datefmt=None):
        """
        Переопределение метода для использования московского времени.

        Параметры:
            record: запись лога
            datefmt: формат даты

        Возвращает:
            str: отформатированное время
        """

        dt = self.converter(record.created)

        if datefmt:
            return dt.strftime(datefmt)
        else:
            return dt.strftime("%Y-%m-%d %H:%M:%S")

def get_moscow_now() -> datetime:
    """
    Получает текущее время в московском часовом поясе.

    Возвращает:
        datetime: Текущее время по МСК
    """

    utc_now = datetime.now(UTC)
    return utc_now.astimezone(MOSCOW_TZ)


def format_moscow_time(dt: Optional[datetime] = None, format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Форматирует время (по умолчанию текущее) по МСК.

    Параметры:
        dt: datetime объект (если None, используется текущее время)
        format_str: формат строки

    Возвращает:
        str: Отформатированная строка времени
    """
    if dt is None:
        dt = get_moscow_now()
    elif dt.tzinfo is None:
        dt = pytz.utc.localize(dt).astimezone(MOSCOW_TZ)
    else:
        dt = dt.astimezone(MOSCOW_TZ)

    return dt.strftime(format_str)


def get_moscow_date() -> str:
    """Получает текущую дату по МСК в формате YYYY-MM-DD"""
    return get_moscow_now().strftime("%Y-%m-%d")


def get_moscow_time() -> str:
    """Получает текущее время по МСК в формате HH:MM:SS"""
    print(get_moscow_now().strftime("%H:%M:%S"))
    return get_moscow_now().strftime("%H:%M:%S")


def get_moscow_weekday() -> int:
    """
    Получает текущий день недели по московскому времени.

    Возвращает:
        int: День недели (1-понедельник, 7-воскресенье)
    """

    return get_moscow_now().isoweekday()


def get_moscow_datetime_components() -> dict:
    """
    Получает компоненты текущего московского времени.

    Возвращает:
        dict: Словарь с компонентами даты и времени
    """

    now = get_moscow_now()
    return {
        'date': now.date(),
        'time': now.time(),
        'year': now.year,
        'month': now.month,
        'day': now.day,
        'hour': now.hour,
        'minute': now.minute,
        'second': now.second,
        'weekday': now.weekday(),  # 0-понедельник, 6-воскресенье
        'isoweekday': now.isoweekday(),  # 1-понедельник, 7-воскресенье
        'timestamp': now.timestamp()
    }