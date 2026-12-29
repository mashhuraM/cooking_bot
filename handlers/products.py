"""Человек написал текст: AI понимает, продукты это или название блюда."""
from aiogram import F, Router
from aiogram.types import Message

from database import queries
from handlers.recipe import send_dishes, send_recipe, wait_ai
from handlers.start import get_lang
from keyboards import menus
from services import ai
from services.texts import t

router = Router()


@router.message(F.text)
async def got_text(message: Message):
    user_id = message.from_user.id
    lang = await get_lang(user_id)
    cuisine = await queries.get_cuisine(user_id) or "any"
    answer = await wait_ai(message, user_id, lang, ai.understand(message.text, cuisine, lang))
    if answer is None:
        return
    if answer["kind"] == "dish" and answer["dish"]:
        await send_recipe(message, user_id, lang, answer["dish"])
    elif answer["kind"] == "products" and answer["dishes"]:
        await send_dishes(message, lang, t(lang, "found"), answer["dishes"][:5])
    else:
        await message.answer(t(lang, "nothing"), reply_markup=menus.main_menu(lang))
