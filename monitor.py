import asyncio
import logging

from datetime import date

from parser import fetch_available_dates

from database import (
    get_known_dates,
    save_dates,
    get_subscribers
)

from config import (
    CHECK_INTERVAL,
    MONITOR_DAYS,
    EVENT_URL
)


logging.basicConfig(level=logging.INFO)


async def monitor_loop(bot):

    initialized = False

    while True:

        try:

            current_dates = set(
                await fetch_available_dates()
            )

            known_dates = await get_known_dates()

            if not initialized:

                await save_dates(current_dates)

                initialized = True

                logging.info(
                    "Начальная загрузка: %s дат",
                    len(current_dates)
                )

            else:

                new_dates = sorted(
                    current_dates - known_dates
                )

                chats = await get_subscribers()

                for event_date in new_dates:

                    formatted = date.fromisoformat(
                        event_date
                    ).strftime("%d.%m.%Y")

                    message = (
                        "🎟 <b>SHM — НОВАЯ ДАТА!</b>\n\n"
                        f"📅 <b>{formatted}</b>\n\n"
                        "Появились билеты на новую дату!\n\n"
                        f'<a href="{EVENT_URL}">'
                        "Открыть билеты</a>"
                    )

                    for chat_id in chats:

                        await bot.send_message(
                            chat_id,
                            message,
                            disable_web_page_preview=True
                        )

                await save_dates(current_dates)

            logging.info("Проверка завершена")

        except Exception:

            logging.exception(
                "Ошибка мониторинга SHM"
            )

        await asyncio.sleep(CHECK_INTERVAL)
