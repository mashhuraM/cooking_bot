import asyncio
import logging

import asyncpg
from aiogram import Bot, Dispatcher

from config import BOT_TOKEN, GEMINI_API_KEY
from database import queries
from handlers import browse, products, recipe, start


async def main():
    logging.basicConfig(level=logging.INFO)
    if not GEMINI_API_KEY:
        logging.warning("Нет GEMINI_API_KEY в .env: меню работает, но AI отвечать не будет")
    try:
        await queries.connect()
    except (OSError, asyncpg.PostgresError) as error:
        print("Не могу подключиться к базе. Проверь пароль в DATABASE_URL и запущен ли PostgreSQL.")
        print("Причина:", error)
        return
    logging.info("База данных подключена")
    bot = Bot(BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(browse.router)
    dp.include_router(recipe.router)
    dp.include_router(products.router)  # всегда последним: ловит любой текст
    try:
        await dp.start_polling(bot)
    finally:
        await queries.close()


if __name__ == "__main__":
    asyncio.run(main())
