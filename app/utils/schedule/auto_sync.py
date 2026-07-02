"""
Модуль автоматической синхронизации расписания.

Назначение:
    Модуль управляет планированием регулярных запусков функции синхронизации расписания.
    - В сентябре и октябре синхронизация выполняется каждый день ночью.
    - В январе (с 12 числа) и феврале — каждый день ночью.
    - В остальные месяцы — один раз в месяц (в последний день месяца).

Основные функции:
    1. schedule_sync_task() — запускает фоновую задачу планировщика.
    2. _should_run_today() — проверяет, нужно ли выполнять синхронизацию сегодня.
    3. _scheduler_loop() — бесконечный цикл, который ждёт подходящего времени и вызывает run_full_sync().

Используемые компоненты:
    - run_full_sync() из app.utils.schedule.worker (или вашего модуля синхронизации)
    - asyncio для фонового выполнения
    - logging для детального логирования всех этапов
"""

import asyncio
import logging
from datetime import datetime, timedelta

from app.utils.schedule.worker import run_full_sync
from app.utils.time.moscow_time import get_moscow_now, format_moscow_time

logger = logging.getLogger(__name__)


async def _should_run_today() -> bool:
    """
    Проверяет, должна ли выполняться синхронизация сегодня.

    Логика:
    1. Для сентября и октября — всегда возвращает True (ежедневная синхронизация).
    2. Для января — True только если день >= 12.
    3. Для февраля — всегда True (ежедневная синхронизация).
    4. Для остальных месяцев — True только если сегодня последний день месяца.

    Возвращает:
        bool: True, если сегодня нужно запустить синхронизацию.
    """

    today = get_moscow_now()
    month = today.month
    day = today.day

    # Сентябрь и октябрь — ежедневная синхронизация
    if month in (9, 10):
        return True

    # Январь — ежедневная синхронизация начиная с 12 числа
    if month == 1:
        return day >= 9

    # Февраль — ежедневная синхронизация
    if month == 2:
        return True

    # Для остальных месяцев — только в последний день месяца
    tomorrow = today + timedelta(days=1)
    return tomorrow.month != month


async def _scheduler_loop():
    """
    Основной цикл планировщика, который:
    1. Проверяет, нужно ли запустить синхронизацию сегодня.
    2. Если нужно — вызывает run_full_sync().
    3. Ждёт до следующего дня (в 03:00 ночи).
    """

    while True:
        now = get_moscow_now()
        # Целевое время: 03:00 по Москве
        target_time = datetime(
            now.year, now.month, now.day, 3, 0, 0,
            tzinfo=now.tzinfo
        )

        # Если текущее время уже после 03:00 — планируем на следующую ночь
        if now >= target_time:
            target_time += timedelta(days=1)

        sleep_seconds = (target_time - now).total_seconds()
        target_time_str = format_moscow_time(target_time)
        logger.info(f"🕒 Следующая автоматическая проверка синхронизации запланирована на {target_time_str} МСК")

        await asyncio.sleep(sleep_seconds)

        if await _should_run_today():
            try:
                logger.info("🚀 Запуск автоматической синхронизации расписания...")
                await run_full_sync()
                logger.info("✅ Автоматическая синхронизация успешно завершена.")
            except Exception as e:
                logger.error(f"❌ Ошибка при автоматической синхронизации: {e}")


async def schedule_sync_task():
    """
    Запускает фоновую задачу планировщика синхронизации расписания.
    """

    logger.info("🗓️ Планировщик синхронизации расписания запущен.")
    await _scheduler_loop()
