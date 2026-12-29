from aiogram import F, Router
from aiogram.types import CallbackQuery

from database import queries
from handlers.recipe import send_dishes, wait_ai
from handlers.start import get_lang
from keyboards.menus import CATEGORIES
from services import ai
from services.texts import t

router = Router()


@router.callback_query(F.data.startswith("cat:") | F.data.startswith("more:"))
async def show_category(call: CallbackQuery):
    await call.answer()
    category = call.data.split(":")[1]
    if category not in CATEGORIES:
        return
    user_id = call.from_user.id
    lang = await get_lang(user_id)
    cuisine = await queries.get_cuisine(user_id) or "any"
    shown_key = f"{cuisine}:{category}" 
    seen = await queries.get_shown(user_id, shown_key) 

    dishes = await wait_ai(call.message, user_id, lang,
                           ai.dishes_for(CATEGORIES[category], cuisine, lang, seen))
    if dishes:
        numbers = await send_dishes(call.message, lang, t(lang, "cat_" + category), dishes, category)
        for number in numbers:
            await queries.add_shown(user_id, shown_key, number)
