"""Запуск Telegram-бота в режиме long polling."""

import asyncio
import signal

from dotenv import load_dotenv

# Конфигурация читает переменные окружения при импорте.
load_dotenv()

from app.bot.main import start_bot, stop_bot  # noqa: E402
from app.core.logging import setup_logging  # noqa: E402


async def run_bot() -> None:
    """Поднять бота и ждать сигнала остановки, затем штатно завершиться."""
    setup_logging()
    await start_bot()

    # Держим процесс живым, пока не прилетит сигнал от systemd/Ctrl-C.
    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop_event.set)

    try:
        await stop_event.wait()
    finally:
        await stop_bot()


def main() -> None:
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
