"""Celery tasks for notifications."""
import logging

from celery import shared_task
from django.contrib.auth import get_user_model

User = get_user_model()
logger = logging.getLogger(__name__)


@shared_task(queue="notifications")
def send_place_approved_notification(place_id: int) -> None:
    """Notify business owner that their place was approved."""
    from apps.places.models import Place
    from .models import Notification, NotificationType

    try:
        place = Place.objects.select_related("owner").get(pk=place_id)
        if not place.owner:
            return

        Notification.objects.create(
            user=place.owner,
            type=NotificationType.PLACE_APPROVED,
            title="Your place has been approved!",
            title_uz=f"Joyingiz tasdiqlandi!",
            title_ru=f"Ваше место одобрено!",
            message=f'"{place.name}" is now live on DUOVEL.',
            message_uz=f'"{place.name}" endi DUOVEL\'da mavjud.',
            message_ru=f'"{place.name}" теперь доступно на DUOVEL.',
            related_place_id=place_id,
        )
        logger.info("Sent place_approved notification for place %s", place_id)
    except Exception as e:
        logger.error("Error sending place_approved notification: %s", e)


@shared_task(queue="notifications")
def send_place_rejected_notification(place_id: int, reason: str = "") -> None:
    """Notify business owner that their place was rejected."""
    from apps.places.models import Place
    from .models import Notification, NotificationType

    try:
        place = Place.objects.select_related("owner").get(pk=place_id)
        if not place.owner:
            return

        Notification.objects.create(
            user=place.owner,
            type=NotificationType.PLACE_REJECTED,
            title="Your place submission was not approved.",
            title_uz="Joyingiz tasdiqlanmadi.",
            title_ru="Ваше место не было одобрено.",
            message=reason or "Please review our guidelines and resubmit.",
            related_place_id=place_id,
        )
        logger.info("Sent place_rejected notification for place %s", place_id)
    except Exception as e:
        logger.error("Error sending place_rejected notification: %s", e)


@shared_task(queue="notifications")
def send_review_notification(review_id: int) -> None:
    """Notify place owner about a new review."""
    from apps.reviews.models import Review
    from .models import Notification, NotificationType

    try:
        review = Review.objects.select_related("place__owner", "user").get(pk=review_id)
        owner = review.place.owner
        if not owner or owner == review.user:
            return

        Notification.objects.create(
            user=owner,
            type=NotificationType.REVIEW,
            title="New review on your place",
            title_uz="Joyingizga yangi sharh",
            title_ru="Новый отзыв на ваше место",
            message=f'{review.user.display_name} left a {review.rating}★ review on "{review.place.name}".',
            related_place_id=review.place_id,
            related_review_id=review_id,
        )
        logger.info("Sent review notification for review %s", review_id)
    except Exception as e:
        logger.error("Error sending review notification: %s", e)


@shared_task(queue="notifications")
def send_telegram_notification(chat_id: int, message: str) -> None:
    """Send a Telegram message via the bot."""
    import asyncio
    from django.conf import settings

    token = settings.TELEGRAM_BOT_TOKEN
    if not token or not chat_id:
        return

    try:
        import httpx
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": message, "parse_mode": "HTML"}
        with httpx.Client(timeout=10) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
        logger.info("Sent Telegram message to %s", chat_id)
    except Exception as e:
        logger.error("Error sending Telegram message: %s", e)


@shared_task(queue="notifications")
def notify_admins(message: str) -> None:
    """Send a notification to all admin Telegram chats."""
    from django.conf import settings
    admin_ids = settings.TELEGRAM_ADMIN_CHAT_IDS
    for chat_id in admin_ids:
        try:
            send_telegram_notification.delay(int(chat_id), message)
        except Exception as e:
            logger.error("Error notifying admin %s: %s", chat_id, e)
