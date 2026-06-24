"""Middlewares for the DUOVEL bot."""
import logging
from typing import Any, Callable, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update, Message, CallbackQuery

from utils.storage import user_storage

logger = logging.getLogger(__name__)


class UserLanguageMiddleware(BaseMiddleware):
    """
    Injects the user's preferred language into handler data.
    Also auto-registers users in Redis on first contact.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        # Extract the Telegram user
        user = None
        if isinstance(event, Update):
            if event.message:
                user = event.message.from_user
            elif event.callback_query:
                user = event.callback_query.from_user

        if user:
            user_data = await user_storage.get_user(user.id)

            # Auto-register on first contact
            if not user_data:
                lang = (user.language_code or "en")[:2]
                if lang not in ("uz", "ru", "en"):
                    lang = "en"
                user_data = {
                    "telegram_id": user.id,
                    "language": lang,
                    "first_name": user.first_name or "",
                    "last_name": user.last_name or "",
                    "username": user.username or "",
                }
                await user_storage.set_user(user.id, user_data)
                logger.info("Auto-registered user %s", user.id)

            data["user_language"] = user_data.get("language", "en")
            data["user_data"] = user_data
        else:
            data["user_language"] = "en"
            data["user_data"] = {}

        return await handler(event, data)


class LoggingMiddleware(BaseMiddleware):
    """Logs all incoming updates."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        if isinstance(event, Update):
            if event.message:
                logger.info(
                    "Message from %s: %s",
                    event.message.from_user.id if event.message.from_user else "?",
                    event.message.text or "[non-text]",
                )
            elif event.callback_query:
                logger.info(
                    "Callback from %s: %s",
                    event.callback_query.from_user.id,
                    event.callback_query.data,
                )
        return await handler(event, data)
