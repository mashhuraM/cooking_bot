import json
from pathlib import Path

LOCALES = Path(__file__).parent.parent / "locales"

TEXTS = {}
for lang in ("ru", "tg", "uz", "en"):
    file = LOCALES / f"{lang}.json"
    TEXTS[lang] = json.loads(file.read_text(encoding="utf-8"))


def t(lang, key):
    return TEXTS[lang][key]
