import os
import aiosqlite

from config import DATABASE_PATH


async def init_db():
    folder = os.path.dirname(DATABASE_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS subscribers (
                chat_id INTEGER PRIMARY KEY
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS dates (
                event_date TEXT PRIMARY KEY
            )
        """)
        await db.commit()


async def add_subscriber(chat_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO subscribers (chat_id) VALUES (?)",
            (chat_id,)
        )
        await db.commit()


async def get_subscribers():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("SELECT chat_id FROM subscribers") as cursor:
            rows = await cursor.fetchall()
    return [row[0] for row in rows]


async def get_known_dates():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute("SELECT event_date FROM dates") as cursor:
            rows = await cursor.fetchall()
    return {row[0] for row in rows}


async def save_dates(dates):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.executemany(
            "INSERT OR IGNORE INTO dates (event_date) VALUES (?)",
            [(event_date,) for event_date in dates]
        )
        await db.commit()
