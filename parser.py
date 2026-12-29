import re
from datetime import date, timedelta

from playwright.async_api import async_playwright

from config import EVENT_URL, MONITOR_DAYS


MONTHS = {
    "января": 1,
    "февраля": 2,
    "марта": 3,
    "апреля": 4,
    "мая": 5,
    "июня": 6,
    "июля": 7,
    "августа": 8,
    "сентября": 9,
    "октября": 10,
    "ноября": 11,
    "декабря": 12,
}


async def fetch_available_dates():

    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=True)

        page = await browser.new_page(locale="ru-RU")

        try:
            await page.goto(
                EVENT_URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            await page.wait_for_timeout(3000)

            text = await page.locator("body").inner_text()

            today = date.today()
            last_day = today + timedelta(days=MONITOR_DAYS)

            found = set()

            pattern = (
                r"(?:пн|вт|ср|чт|пт|сб|вс)"
                r"\s+(\d{1,2})\s+"
                r"(января|февраля|марта|апреля|мая|июня|"
                r"июля|августа|сентября|октября|ноября|декабря)"
            )

            for day, month_name in re.findall(
                pattern, text.lower()
            ):

                month = MONTHS[month_name]

                year = today.year

                try:
                    event_date = date(
                        year,
                        month,
                        int(day)
                    )
                except ValueError:
                    continue

                if event_date < today - timedelta(days=30):
                    event_date = date(
                        year + 1,
                        month,
                        int(day)
                    )

                if today <= event_date <= last_day:
                    found.add(event_date.isoformat())

            if not found:
                raise RuntimeError(
                    "Не удалось обнаружить даты календаря. "
                    "Нельзя считать пустой результат отсутствием билетов."
                )

            return sorted(found)

        finally:
            await browser.close()
