import json
from pathlib import Path

FILE = Path(__file__).parent.parent / "data" / "products.json"
PRODUCTS = json.loads(FILE.read_text(encoding="utf-8"))

# словарь «слово -> код»: и «яйца», и «тухм» ведут к egg
WORDS = {}
for code, names in PRODUCTS.items():
    for lang in ("ru", "tg", "uz", "en"):
        WORDS[names[lang]] = code
    for word in names["other"]:
        WORDS[word] = code


def parse(text):
    found = []
    unknown = []
    for word in text.lower().split(","):
        word = word.strip()
        if word in WORDS:
            found.append(WORDS[word])
        elif word:
            unknown.append(word)
    return found, unknown
