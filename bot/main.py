"""DUOVEL Telegram Bot — main entry point."""
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage

from config import settings
from handlers import commands, errors
from middlewares.user_language import LoggingMiddleware, UserLanguageMiddleware
from utils.api_client import api_client
from utils.storage import user_storage

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot) -> None:
    logger.info("Bot starting up...")
    await user_storage.connect()

    me = await bot.get_me()
    logger.info("Bot @%s is running", me.username)

    # Notify admins
    for chat_id in settings.admin_chat_ids:
        try:
            await bot.send_message(chat_id, "🟢 DUOVEL Bot started successfully.")
        except Exception as e:
            logger.warning("Could not notify admin %s: %s", chat_id, e)


async def on_shutdown(bot: Bot) -> None:
    logger.info("Bot shutting down...")
    await user_storage.close()
    await api_client.close()

    for chat_id in settings.admin_chat_ids:
        try:
            await bot.send_message(chat_id, "🔴 DUOVEL Bot stopped.")
        except Exception:
            pass


async def main() -> None:
    if not settings.telegram_bot_token:
        logger.error("TELEGRAM_BOT_TOKEN is not set. Exiting.")
        sys.exit(1)

    # FSM storage backed by Redis
    storage = RedisStorage.from_url(settings.redis_url)

    bot = Bot(
        token=settings.telegram_bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )

    dp = Dispatcher(storage=storage)

    # Middlewares (order matters — outer to inner)
    dp.update.outer_middleware(LoggingMiddleware())
    dp.update.outer_middleware(UserLanguageMiddleware())

    # Routers
    dp.include_router(commands.router)
    dp.include_router(errors.router)

    # Lifecycle hooks
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    logger.info("Starting polling...")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    asyncio.run(main())
