from urllib.parse import quote_plus

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from services.texts import t

# код категории -> как объяснить её AI
CATEGORIES = {
    "breakfast": "breakfast",
    "dinner": "dinner",
    "hot": "hot main dishes",
    "soup": "soups",
    "salad": "salads",
    "fastfood": "homemade fast food",
    "dessert": "sweets and desserts",
}

# код кухни -> флаг. Название на каждом языке лежит в locales: cuisine_tajik и так далее
CUISINES = {
    "any": "🌍", "tajik": "🇹🇯", "uzbek": "🇺🇿", "russian": "🇷🇺", "turkish": "🇹🇷",
    "italian": "🇮🇹", "korean": "🇰🇷", "georgian": "🇬🇪", "chinese": "🇨🇳", "japanese": "🇯🇵",
    "indian": "🇮🇳", "arabic": "🧆", "mexican": "🇲🇽", "american": "🇺🇸",
}


def _button(text, data):
    return InlineKeyboardButton(text=text, callback_data=data)


def languages():
    return InlineKeyboardMarkup(inline_keyboard=[
        [_button("🇷🇺 Русский", "lang:ru"), _button("🇹🇯 Тоҷикӣ", "lang:tg")],
        [_button("🇺🇿 Oʻzbekcha", "lang:uz"), _button("🇬🇧 English", "lang:en")],
    ])


def cuisine_name(lang, code):
    return f"{CUISINES[code]} {t(lang, 'cuisine_' + code)}"


def cuisines(lang):
    buttons = [_button(cuisine_name(lang, code), "cuisine:" + code) for code in CUISINES]
    return InlineKeyboardMarkup(inline_keyboard=[buttons[i:i + 2] for i in range(0, len(buttons), 2)])


def main_menu(lang):
    """Категории по две в ряд, внизу продукты, кухня и язык."""
    buttons = [_button(t(lang, "cat_" + code), "cat:" + code) for code in CATEGORIES]
    buttons.append(_button(t(lang, "btn_cuisine"), "cuisine"))
    rows = [buttons[i:i + 2] for i in range(0, len(buttons), 2)]
    rows.append([_button(t(lang, "btn_products"), "products")])
    rows.append([_button(t(lang, "btn_language"), "language")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def dish_list(lang, dishes, category=None):
    """dishes: список пар (номер, название)."""
    rows = [[_button(name[:60], f"dish:{number}")] for number, name in dishes]
    if category:
        rows.append([_button(t(lang, "btn_other"), f"more:{category}")])
    rows.append([_button(t(lang, "btn_menu"), "menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def recipe_card(lang, name):
    search = quote_plus(f"{name} {t(lang, 'video_word')}")
    url = "https://www.youtube.com/results?search_query=" + search
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "btn_video"), url=url)],
        [_button(t(lang, "btn_menu"), "menu")],
    ])
