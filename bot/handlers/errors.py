"""Error handlers for the DUOVEL bot."""
import logging

from aiogram import Router
from aiogram.types import ErrorEvent

from locales.strings import t
from utils.storage import user_storage

logger = logging.getLogger(__name__)
router = Router(name="errors")


@router.errors()
async def global_error_handler(event: ErrorEvent) -> bool:
    """Catch and log all unhandled bot errors."""
    logger.exception(
        "Unhandled error for update %s: %s",
        event.update.update_id if event.update else "?",
        event.exception,
    )

    # Try to notify the user
    try:
        if event.update and event.update.message:
            msg = event.update.message
            tid = msg.from_user.id if msg.from_user else None
            lang = await user_storage.get_language(tid) if tid else "en"
            await msg.answer(t("error_generic", lang))
        elif event.update and event.update.callback_query:
            cq = event.update.callback_query
            lang = await user_storage.get_language(cq.from_user.id)
            await cq.answer(t("error_generic", lang), show_alert=True)
    except Exception as e:
        logger.error("Could not notify user of error: %s", e)

    return True  # Mark error as handled
