"""Следит, чтобы один человек не потратил весь бесплатный лимит AI."""
from config import AI_DAY_LIMIT
from database import queries


async def spend(user_id):
    return await queries.spend_ai(user_id, AI_DAY_LIMIT)
