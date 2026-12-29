import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

from config import BOT_TOKEN, CHECK_INTERVAL, MONITOR_DAYS

from database import (
    init_db,
    add_subscriber
)

from monitor import monitor_loop


logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)

dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message):

    await add_subscriber(message.chat.id)

    await message.answer(
        "✅ SHM Ticket Monitor подключён!\n\n"
        f"Проверка: каждые {CHECK_INTERVAL} секунд.\n"
        f"Период: сегодня + {MONITOR_DAYS} дней.\n\n"
        "Сообщу, когда появится новая дата с билетами."
    )


@dp.message(Command("status"))
async def status(message: Message):

    await message.answer(
        "🟢 Бот работает.\n"
        f"Проверка каждые {CHECK_INTERVAL} секунд."
    )


async def main():

    await init_db()

    asyncio.create_task(
        monitor_loop(bot)
    )

    await dp.start_polling(bot)


if __name__ == "__main__":

    asyncio.run(main())
