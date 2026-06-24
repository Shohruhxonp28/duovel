"""Signals for the users app."""
import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User

logger = logging.getLogger(__name__)


@receiver(post_save, sender=User)
def user_post_save(sender, instance: User, created: bool, **kwargs) -> None:
    """Handle post-save actions for users."""
    if created:
        logger.info("New user created: %s (telegram_id=%s)", instance.display_name, instance.telegram_id)
