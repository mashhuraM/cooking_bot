"""Все запросы к базе PostgreSQL. Другие файлы работают с базой только отсюда."""
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

import asyncpg

from config import DATABASE_URL

SCHEMA = Path(__file__).parent / "schema.sql"

pool = None  # несколько готовых подключений к базе, общие для всего бота


async def connect():
    """Подключается к базе. Если базы или таблиц ещё нет, создаёт их."""
    global pool
    try:
        pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
    except asyncpg.InvalidCatalogNameError:
        await _create_database()
        pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
    await pool.execute(SCHEMA.read_text(encoding="utf-8"))


async def _create_database():
    name = unquote(urlsplit(DATABASE_URL).path.lstrip("/"))
    # база postgres есть всегда, через неё создаём свою
    conn = await asyncpg.connect(DATABASE_URL, database="postgres")
    try:
        await conn.execute('CREATE DATABASE "{}"'.format(name.replace('"', '""')))
    finally:
        await conn.close()


async def close():
    if pool:
        await pool.close()


# --- люди ---

async def get_lang(user_id):
    """Язык человека или None, если он ещё не выбирал."""
    return await pool.fetchval("SELECT lang FROM users WHERE id = $1", user_id)


async def set_lang(user_id, lang):
    await pool.execute(
        "INSERT INTO users (id, lang) VALUES ($1, $2) "
        "ON CONFLICT (id) DO UPDATE SET lang = $2",
        user_id, lang,
    )


async def get_cuisine(user_id):
    """Кухня человека или None, если он ещё не выбирал."""
    return await pool.fetchval("SELECT cuisine FROM users WHERE id = $1", user_id)


async def set_cuisine(user_id, cuisine):
    await pool.execute(
        "INSERT INTO users (id, cuisine) VALUES ($1, $2) "
        "ON CONFLICT (id) DO UPDATE SET cuisine = $2",
        user_id, cuisine,
    )


async def spend_ai(user_id, limit):
    """Записывает один запрос к AI. Возвращает False, если на сегодня лимит закончился."""
    count = await pool.fetchval(
        """
        INSERT INTO users (id, ai_day, ai_count) VALUES ($1, current_date, 1)
        ON CONFLICT (id) DO UPDATE SET
            ai_count = CASE WHEN users.ai_day = current_date THEN users.ai_count + 1 ELSE 1 END,
            ai_day = current_date
        WHERE users.ai_day IS DISTINCT FROM current_date OR users.ai_count < $2
        RETURNING ai_count
        """,
        user_id, limit,
    )
    return count is not None


async def delete_user(user_id):
    """Удаляет человека и всё, что с ним связано."""
    await pool.execute("DELETE FROM users WHERE id = $1", user_id)


# --- блюда ---

async def save_dish(name):
    """Сохраняет название и возвращает номер. Если блюдо уже есть, номер тот же."""
    return await pool.fetchval(
        "INSERT INTO dishes (name) VALUES ($1) "
        "ON CONFLICT (name) DO UPDATE SET name = $1 RETURNING id",
        name,
    )


async def get_dish(dish_id):
    return await pool.fetchval("SELECT name FROM dishes WHERE id = $1", dish_id)


async def get_shown(user_id, category):
    rows = await pool.fetch(
        "SELECT d.name FROM shown_dishes s JOIN dishes d ON d.id = s.dish_id "
        "WHERE s.user_id = $1 AND s.category = $2 ORDER BY s.shown_at DESC LIMIT 30",
        user_id, category,
    )
    return [row["name"] for row in rows]


async def add_shown(user_id, category, dish_id):
    await pool.execute(
        "INSERT INTO shown_dishes (user_id, category, dish_id) VALUES ($1, $2, $3) "
        "ON CONFLICT (user_id, category, dish_id) DO UPDATE SET shown_at = now()",
        user_id, category, dish_id,
    )


# --- рецепты ---

async def get_recipe(lang, dish):
    data = await pool.fetchval(
        "SELECT data FROM recipes WHERE lang = $1 AND dish = $2", lang, dish.lower()
    )
    return json.loads(data) if data else None


async def save_recipe(lang, dish, recipe):
    await pool.execute(
        "INSERT INTO recipes (lang, dish, data) VALUES ($1, $2, $3) ON CONFLICT DO NOTHING",
        lang, dish.lower(), json.dumps(recipe, ensure_ascii=False),
    )
