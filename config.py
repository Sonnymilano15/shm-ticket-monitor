import os

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN")

CHECK_INTERVAL = 30

EVENT_URL = (
    "https://tickets.shm.ru/event/"
    "8D2196DC8063714C0257D60E03D7BDE1CF2AD47A/"
)

MONITOR_DAYS = 16
DATABASE_PATH = "data/monitor.db"
