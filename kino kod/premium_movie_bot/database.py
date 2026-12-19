import aiosqlite

DB_NAME = "movie_bot.db"


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                is_vip INTEGER NOT NULL DEFAULT 0,
                joined_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS films (
                code TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                quality TEXT,
                language TEXT,
                year INTEGER,
                channel_message_id INTEGER NOT NULL,
                is_vip INTEGER NOT NULL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS episodes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL,
                title TEXT NOT NULL,
                season INTEGER NOT NULL,
                episode INTEGER NOT NULL,
                channel_message_id INTEGER NOT NULL,
                UNIQUE(code, season, episode)
            )
        """)
        await db.commit()


async def add_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT OR IGNORE INTO users(user_id) VALUES (?)", (user_id,))
        await db.commit()


async def add_film(**kwargs):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO films(code,title,quality,language,year,channel_message_id,is_vip)
            VALUES (:code,:title,:quality,:language,:year,:channel_message_id,:is_vip)
        """, kwargs)
        await db.commit()


async def get_film(code):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute("SELECT * FROM films WHERE code=?", (code,))
        row = await cur.fetchone()
        return dict(row) if row else None


async def add_episode(**kwargs):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO episodes(code,title,season,episode,channel_message_id)
            VALUES (:code,:title,:season,:episode,:channel_message_id)
        """, kwargs)
        await db.commit()


async def get_episodes(code):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT * FROM episodes WHERE code=? ORDER BY season,episode", (code,)
        )
        rows = await cur.fetchall()
        return [dict(row) for row in rows]


async def get_stats():
    async with aiosqlite.connect(DB_NAME) as db:
        result = {}
        for key, query in {
            "users": "SELECT COUNT(*) FROM users",
            "films": "SELECT COUNT(*) FROM films",
            "episodes": "SELECT COUNT(*) FROM episodes",
            "vip": "SELECT COUNT(*) FROM users WHERE is_vip=1"
        }.items():
            cur = await db.execute(query)
            result[key] = (await cur.fetchone())[0]
        return result


async def list_films(limit=20):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(
            "SELECT code,title,year FROM films ORDER BY created_at DESC LIMIT ?",
            (limit,)
        )
        rows = await cur.fetchall()
        return [dict(row) for row in rows]


async def set_vip(user_id, enabled=True):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO users(user_id,is_vip) VALUES (?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET is_vip=excluded.is_vip",
            (user_id, int(enabled))
        )
        await db.commit()


async def is_vip(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT is_vip FROM users WHERE user_id=?", (user_id,))
        row = await cur.fetchone()
        return bool(row and row[0])
