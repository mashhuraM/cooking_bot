"""Ищет свободное фото блюда в Википедии. Не нашёл похожего: возвращает None."""
import asyncio
import logging
import re
from urllib.parse import quote

import aiohttp

URL = "https://en.wikipedia.org/w/api.php"
HEADERS = {"User-Agent": "ChiPazemBot/1.0 (Telegram recipe bot)"}


def _words(text):
    return {word[:5] for word in re.findall(r"[a-z]{4,}", text.lower())}


async def find_photo(query):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": query, "gsrlimit": "3", "prop": "pageimages",
        "piprop": "thumbnail|name", "pithumbsize": "960", "pilicense": "free",
    }
    try:
        timeout = aiohttp.ClientTimeout(total=15)
        async with aiohttp.ClientSession(headers=HEADERS, timeout=timeout) as session:
            async with session.get(URL, params=params) as response:
                data = await response.json()
            pages = data.get("query", {}).get("pages", {}).values()
            for page in sorted(pages, key=lambda p: p["index"]):
                # название статьи должно быть похоже на блюдо, иначе фото будет чужое
                if "thumbnail" in page and _words(query) & _words(page["title"]):
                    async with session.get(page["thumbnail"]["source"]) as response:
                        response.raise_for_status()
                        photo = await response.read()
                    source = "https://commons.wikimedia.org/wiki/File:" + quote(page["pageimage"])
                    return photo, source
    except (aiohttp.ClientError, asyncio.TimeoutError, KeyError, ValueError) as error:
        logging.warning("Фото не загрузилось: %r", error)
    return None
