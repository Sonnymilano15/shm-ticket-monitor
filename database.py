import aiosqlite
import os

from config import DATABASE_PATH


async def init_db():
    os.makedirs("data", exist_ok=True)

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_key TEXT UNIQUE,
                event_date TEXT,
                event_time TEXT,
                tickets_count INTEGER,
                available INTEGER,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()


async def get_snapshot():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        async with db.execute(
            "SELECT session_key, event_date, event_time, "
            "tickets_count, available FROM snapshots"
        ) as cursor:
            rows = await cursor.fetchall()

    return {
        row[0]: {
            "date": row[1],
            "time": row[2],
            "tickets": row[3],
            "available": row[4]
        }
        for row in rows
    }


async def save_snapshot(sessions):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        for session in sessions:
            await db.execute("""
                INSERT INTO snapshots (
                    session_key, event_date, event_time,
                    tickets_count, available
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_key) DO UPDATE SET
                    tickets_count = excluded.tickets_count,
                    available = excluded.available,
                    updated_at = CURRENT_TIMESTAMP
            """, (
                session["key"],
                session["date"],
                session["time"],
                session.get("tickets"),
                session.get("available", 1)
            ))

        await db.commit()
