"""Старт: выбор языка, выбор кухни и главное меню с категориями."""
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message

from database import queries
from keyboards import menus
from services.texts import t

router = Router()

CHOOSE ='''
☕️ Cook·With·Me
━━━━━━━━━━━━━━
Русский  ·  Выберите язык
Тоҷикӣ  ·  Забонро интихоб кунед
Oʻzbekcha  ·  Tilni tanlang
English  ·  Choose your language
━━━━━━━━━━━━━━
🍲 Приятного аппетита!'''


async def get_lang(user_id):
    return await queries.get_lang(user_id) or "ru"


async def send_menu(message, user_id):
    """Чего ещё не знаем, то и спрашиваем: язык, потом кухня. Знаем всё: показываем меню."""
    lang = await queries.get_lang(user_id)
    cuisine = await queries.get_cuisine(user_id)
    if not lang:
        await message.answer(CHOOSE, reply_markup=menus.languages())
    elif not cuisine:
        await message.answer(t(lang, "choose_cuisine"), reply_markup=menus.cuisines(lang))
    else:
        text = f"{t(lang, 'menu')}\n\n{t(lang, 'your_cuisine')} {menus.cuisine_name(lang, cuisine)}"
        await message.answer(text, reply_markup=menus.main_menu(lang))


@router.message(CommandStart())
async def start(message: Message):
    await send_menu(message, message.from_user.id)


@router.message(Command("delete"))
async def delete_me(message: Message):
    lang = await get_lang(message.from_user.id)
    await queries.delete_user(message.from_user.id)
    await message.answer(t(lang, "deleted"))


@router.callback_query(F.data == "language")
async def change_language(call: CallbackQuery):
    await call.answer()
    await call.message.answer(CHOOSE, reply_markup=menus.languages())


@router.callback_query(F.data.startswith("lang:"))
async def save_language(call: CallbackQuery):
    await call.answer()
    await queries.set_lang(call.from_user.id, call.data.split(":")[1])
    await send_menu(call.message, call.from_user.id)


@router.callback_query(F.data == "cuisine")
async def change_cuisine(call: CallbackQuery):
    await call.answer()
    lang = await get_lang(call.from_user.id)
    await call.message.answer(t(lang, "choose_cuisine"), reply_markup=menus.cuisines(lang))


@router.callback_query(F.data.startswith("cuisine:"))
async def save_cuisine(call: CallbackQuery):
    await call.answer()
    await queries.set_cuisine(call.from_user.id, call.data.split(":")[1])
    await send_menu(call.message, call.from_user.id)


@router.callback_query(F.data == "menu")
async def show_menu(call: CallbackQuery):
    await call.answer()
    await send_menu(call.message, call.from_user.id)


@router.callback_query(F.data == "products")
async def ask_products(call: CallbackQuery):
    await call.answer()
    await call.message.answer(t(await get_lang(call.from_user.id), "ask_products"))
