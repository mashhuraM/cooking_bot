import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
DATABASE_URL = os.getenv("DATABASE_URL")
ADMIN_ID = int(os.getenv("ADMIN_ID") or 0)

# AI
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
AI_MODEL = os.getenv("AI_MODEL") or "gemini-3.1-flash-lite"
AI_DAY_LIMIT = 30  # сколько запросов к AI в день может сделать один человек

if not BOT_TOKEN:
    raise ValueError("Нет BOT_TOKEN. Проверь файл .env")
if not DATABASE_URL:
    raise ValueError("Нет DATABASE_URL. Проверь файл .env")
