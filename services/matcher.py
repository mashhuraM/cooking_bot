import json
from pathlib import Path

FOLDER = Path(__file__).parent.parent / "data" / "recipes"
MAX_MISSING = 2  # сколько продуктов может не хватать

RECIPES = []
for file in FOLDER.glob("*.json"):
    text = file.read_text(encoding="utf-8")
    if text.strip():  # пустые файлы пропускаем
        RECIPES.extend(json.loads(text))


def find(products):
    result = []
    for recipe in RECIPES:
        missing = [p for p in recipe["products"] if p not in products]
        has_something = len(missing) < len(recipe["products"])
        if has_something and len(missing) <= MAX_MISSING:
            result.append((recipe, missing))
    result.sort(key=lambda pair: len(pair[1]))
    return result
