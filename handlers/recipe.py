"""Список блюд и карточка: фото, продукты, шаги, видео."""
import logging
from contextlib import suppress

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.types import BufferedInputFile, CallbackQuery

from database import queries
from handlers.start import get_lang
from keyboards import menus
from services import ai, limits
from services.photos import find_photo
from services.texts import t

router = Router()

busy = set()  # люди, которым AI отвечает прямо сейчас (в базе это не нужно)


async def wait_ai(message, user_id, lang, question):
    """Показывает «Думаю...», ждёт ответ AI и сообщает об ошибках. При ошибке вернёт None."""
    if user_id in busy:
        question.close()
        return None
    busy.add(user_id)
    waiting = None
    try:
        if not await limits.spend(user_id):
            await message.answer(t(lang, "ai_limit"))
            return None
        waiting = await message.answer(t(lang, "wait"))
        return await question
    except ai.AIError as error:
        logging.error("AI: %s", error)
        await message.answer(t(lang, "ai_busy" if error.busy else "ai_error"))
        return None
    finally:
        question.close()
        busy.discard(user_id)
        if waiting:
            with suppress(TelegramAPIError):
                await waiting.delete()


async def send_dishes(message, lang, title, dishes, category=None):
    lines, buttons = [title], []
    for dish in dishes:
        lines += ["", f"🍽 {dish['name']} ~ {dish['minutes']} {t(lang, 'min')}"]
        if category is None:
            missing = ", ".join(dish["missing"])
            lines.append(f"{t(lang, 'need')} {missing}" if missing else t(lang, "have_all"))
        buttons.append((await queries.save_dish(dish["name"]), dish["name"]))
    await message.answer("\n".join(lines)[:4000], reply_markup=menus.dish_list(lang, buttons, category))
    return [number for number, name in buttons]


async def send_recipe(message, user_id, lang, dish):
    r = await queries.get_recipe(lang, dish)  # сначала ищем в базе
    if r is None:
        r = await wait_ai(message, user_id, lang, ai.recipe(dish, lang))
        if r is None:
            return
        await queries.save_recipe(lang, dish, r)

    lines = [f"🍲 {r['name']}", "~~~~~~~~~~~~",
             f"⏱ {r['minutes']} {t(lang, 'min')}  •  👥 {r['servings']}", "", t(lang, "ingredients")]
    lines += [f"• {item}" for item in r["ingredients"]]
    lines += ["", t(lang, "steps")]
    lines += [f"{number}. {step}" for number, step in enumerate(r["steps"], 1)]
    text = "\n".join(lines)[:3800] + "\n\n" + t(lang, "ai_note")
    await message.answer(text, reply_markup=menus.recipe_card(lang, r["name"]))

    # фото ищем после текста, чтобы человек не ждал
    photo = await find_photo(r["photo_query"])
    if photo:
        with suppress(TelegramAPIError):  # фото не отправилось: не страшно, рецепт уже пришёл
            await message.answer_photo(BufferedInputFile(photo[0], "dish.jpg"), caption=f"📷 {photo[1]}")


@router.callback_query(F.data.startswith("dish:"))
async def open_dish(call: CallbackQuery):
    await call.answer()
    lang = await get_lang(call.from_user.id)
    dish = await queries.get_dish(int(call.data.split(":")[1]))
    if dish is None:  # такого номера в базе нет
        await call.message.answer(t(lang, "old_button"), reply_markup=menus.main_menu(lang))
        return
    await send_recipe(call.message, call.from_user.id, lang, dish)
