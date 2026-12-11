import asyncio
import logging
from html import escape

import anthropic
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.services.ascii import generate_ascii_art
from app.services.llm import PROVIDER_NAME, LLMConfigurationError

router = Router(name="ascii")
log = logging.getLogger("app")


@router.message(Command("ascii"))
async def cmd_ascii(message: Message) -> None:
    assert message.bot is not None  # aiogram populates this for incoming updates
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
    try:
        result = await asyncio.to_thread(generate_ascii_art)
    except (anthropic.AuthenticationError, LLMConfigurationError):
        await message.answer(f"⚠️ Ключ {PROVIDER_NAME} API отсутствует или недействителен.")
        return
    except anthropic.APIError as e:
        log.exception("%s API error in /ascii", PROVIDER_NAME)
        await message.answer(f"⚠️ Ошибка {PROVIDER_NAME} API: {escape(e.message)}")
        return

    text = f"<b>{escape(result.subject)}</b>\n<pre>{escape(result.art)}</pre>"
    await message.answer(text, parse_mode="HTML")
